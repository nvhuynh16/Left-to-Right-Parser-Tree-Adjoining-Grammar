"""
Derivation pattern extraction tools for non-lexicalized TAG testing.

Extracts structural patterns from lexicalized TAG datasets and converts them
to test cases compatible with the non-lexicalized TAG parser.
"""

from typing import Dict, List, Tuple, Optional, Set, Any
from pathlib import Path
import json
import re
from dataclasses import dataclass, asdict
from enum import Enum

from .grammar import TAGGrammar, ElementaryTree
from .tree_structures import Tree, TreeIter


class ComplexityLevel(Enum):
    """Complexity levels for test cases based on derivation patterns."""
    SIMPLE = 1      # Single initial tree, no adjunctions
    MODERATE = 2    # 1-2 adjunctions, depth ≤ 3
    COMPLEX = 3     # 2-4 adjunctions, depth ≤ 4
    ADVANCED = 4    # 4+ adjunctions, depth > 4


@dataclass
class DerivationPattern:
    """Represents an abstract derivation pattern extracted from datasets."""
    
    operation_sequence: List[str]  # ["substitute", "substitute", "adjoin"]
    tree_count: int               # Number of elementary trees involved
    max_depth: int               # Maximum derivation depth
    adjunction_count: int        # Number of adjunction operations
    complexity: ComplexityLevel  # Derived complexity level
    phenomena: List[str]         # Linguistic phenomena tested (e.g., "coordination", "recursion")
    abstract_tokens: List[str]   # Abstract tokens for non-lexicalized parser
    source: str                  # Source dataset
    description: str             # Human-readable description


@dataclass  
class StructuralTemplate:
    """Template for elementary tree shapes without lexical content."""
    
    root_category: str           # Root node category (S, NP, VP, etc.)
    is_auxiliary: bool          # Whether this is an auxiliary tree
    children: List[str]         # Child node categories
    substitution_sites: List[int] # Indices of substitution nodes
    foot_node_index: Optional[int] # Index of foot node (for auxiliary trees)
    abstraction_level: str      # "syntactic", "semantic", "functional"
    

class DerivationExtractor:
    """Extracts derivation patterns from various TAG dataset formats."""
    
    def __init__(self):
        """Initialize the extractor."""
        self.patterns: List[DerivationPattern] = []
        self.templates: List[StructuralTemplate] = []
        self.complexity_metrics = {
            ComplexityLevel.SIMPLE: {"max_depth": 2, "max_adjunctions": 0},
            ComplexityLevel.MODERATE: {"max_depth": 3, "max_adjunctions": 2},
            ComplexityLevel.COMPLEX: {"max_depth": 4, "max_adjunctions": 4},
            ComplexityLevel.ADVANCED: {"max_depth": 5, "max_adjunctions": float('inf')}
        }
    
    def extract_from_tagbank_format(self, tagbank_data: str) -> List[DerivationPattern]:
        """
        Extract patterns from TAGbank format derivations.
        
        Args:
            tagbank_data: TAGbank format string
            
        Returns:
            List of extracted derivation patterns
        """
        patterns = []
        
        # Parse TAGbank format (simplified parsing for demo)
        lines = tagbank_data.strip().split('\n')
        current_derivation = []
        
        for line in lines:
            if line.strip():
                # Parse TAGbank fields: idx, lex, pos, elem, rhs, lhs
                if '\t' in line:
                    fields = line.split('\t')
                    if len(fields) >= 4:
                        idx, lex, pos, elem = fields[:4]
                        operation = "substitute" if elem.startswith("initial") else "adjoin"
                        current_derivation.append(operation)
            else:
                # End of sentence - create pattern
                if current_derivation:
                    pattern = self._create_pattern_from_operations(
                        current_derivation, 
                        source="TAGbank",
                        phenomena=self._detect_phenomena(current_derivation)
                    )
                    patterns.append(pattern)
                    current_derivation = []
        
        return patterns
    
    def extract_from_xtag_trees(self, xtag_trees: List[Dict]) -> List[StructuralTemplate]:
        """
        Extract structural templates from XTAG elementary trees.
        
        Args:
            xtag_trees: List of XTAG tree dictionaries
            
        Returns:
            List of structural templates
        """
        templates = []
        
        for tree_data in xtag_trees:
            template = self._extract_tree_template(tree_data)
            if template:
                templates.append(template)
        
        return templates
    
    def extract_from_ltag_spinal(self, spinal_data: str) -> List[DerivationPattern]:
        """
        Extract patterns from LTAG-spinal format.
        
        Args:
            spinal_data: LTAG-spinal derivation string
            
        Returns:
            List of extracted patterns
        """
        patterns = []
        
        # Parse spinal format
        lines = spinal_data.strip().split('\n')
        
        for line in lines:
            if line.startswith('#') and 'spine:' in line:
                # Extract spine operations
                operations = self._parse_spinal_operations(line)
                if operations:
                    pattern = self._create_pattern_from_operations(
                        operations,
                        source="LTAG-spinal", 
                        phenomena=self._detect_spinal_phenomena(line)
                    )
                    patterns.append(pattern)
        
        return patterns
    
    def extract_from_ccg_derivations(self, ccg_data: str) -> List[DerivationPattern]:
        """
        Extract comparable patterns from CCG derivations for cross-formalism testing.
        
        Args:
            ccg_data: CCGbank derivation data
            
        Returns:
            List of adapted patterns for TAG testing
        """
        patterns = []
        
        # CCG operations can be mapped to TAG-like operations
        # This provides cross-formalism complexity metrics
        ccg_operations = self._parse_ccg_operations(ccg_data)
        
        for ops in ccg_operations:
            # Map CCG complexity to TAG operations
            tag_operations = self._map_ccg_to_tag_operations(ops)
            if tag_operations:
                pattern = self._create_pattern_from_operations(
                    tag_operations,
                    source="CCG-adapted",
                    phenomena=["cross-formalism"]
                )
                patterns.append(pattern)
        
        return patterns
    
    def generate_test_suite(
        self, 
        complexity_levels: List[ComplexityLevel] = None,
        phenomena_filter: List[str] = None,
        max_cases_per_level: int = 10
    ) -> List[DerivationPattern]:
        """
        Generate a test suite based on extracted patterns.
        
        Args:
            complexity_levels: Which complexity levels to include
            phenomena_filter: Filter by specific phenomena
            max_cases_per_level: Maximum test cases per complexity level
            
        Returns:
            Filtered and organized test suite
        """
        if complexity_levels is None:
            complexity_levels = list(ComplexityLevel)
        
        test_suite = []
        
        for level in complexity_levels:
            level_patterns = [p for p in self.patterns if p.complexity == level]
            
            if phenomena_filter:
                level_patterns = [
                    p for p in level_patterns 
                    if any(phenom in p.phenomena for phenom in phenomena_filter)
                ]
            
            # Sample patterns for this level
            selected = level_patterns[:max_cases_per_level]
            test_suite.extend(selected)
        
        return test_suite
    
    def convert_to_abstract_grammar(self, patterns: List[DerivationPattern]) -> TAGGrammar:
        """
        Convert extracted patterns to abstract TAG grammar for testing.
        
        Args:
            patterns: List of derivation patterns
            
        Returns:
            Abstract TAG grammar suitable for non-lexicalized parser
        """
        grammar = TAGGrammar(distinguished_symbol="R")
        
        # Create elementary trees based on patterns
        tree_id = 1
        
        for pattern in patterns:
            if pattern.complexity == ComplexityLevel.SIMPLE:
                # Create initial trees for simple patterns
                tree = ElementaryTree.initial("R")
                root_tree = Tree({"token": "R", "type": "n"})
                root_iter = root_tree.get_iter()
                
                # Add children based on abstract tokens
                for i, token in enumerate(pattern.abstract_tokens):
                    root_iter.add_child({"token": token, "type": "s"})
                
                tree.tree = root_tree
                grammar.add_tree(tree, tree_id=tree_id, description=pattern.description)
                tree_id += 1
            
            elif pattern.adjunction_count > 0:
                # Create auxiliary trees for complex patterns
                tree = ElementaryTree.auxiliary("a")  # Generic action category
                root_tree = Tree({"token": "a", "type": "a"})
                root_iter = root_tree.get_iter()
                
                # Add structure based on operation sequence
                for i, op in enumerate(pattern.operation_sequence):
                    if op == "adjoin":
                        if i == 0:  # Foot node
                            root_iter.add_child({"token": "a", "type": "a"})
                            tree.foot_node_iter = root_iter.get_child_iter(0)
                        else:
                            # Additional adjunction sites
                            root_iter.add_child({"token": "o", "type": "o"})
                
                tree.tree = root_tree
                grammar.add_tree(tree, tree_id=tree_id, description=pattern.description)
                tree_id += 1
        
        return grammar
    
    def _create_pattern_from_operations(
        self, 
        operations: List[str], 
        source: str,
        phenomena: List[str]
    ) -> DerivationPattern:
        """Create a derivation pattern from operation sequence."""
        
        adjunction_count = operations.count("adjoin")
        depth = len(operations)  # Simplified depth calculation
        
        # Determine complexity level
        if adjunction_count == 0 and depth <= 2:
            complexity = ComplexityLevel.SIMPLE
        elif adjunction_count <= 2 and depth <= 3:
            complexity = ComplexityLevel.MODERATE
        elif adjunction_count <= 4 and depth <= 4:
            complexity = ComplexityLevel.COMPLEX
        else:
            complexity = ComplexityLevel.ADVANCED
        
        # Map to abstract tokens (simplified mapping)
        abstract_tokens = []
        for op in operations:
            if op == "substitute":
                abstract_tokens.extend(["r", "s"])  # Reading, subject
            elif op == "adjoin":
                abstract_tokens.append("o")  # Optional modifier
        
        return DerivationPattern(
            operation_sequence=operations,
            tree_count=len(set(operations)),
            max_depth=depth,
            adjunction_count=adjunction_count,
            complexity=complexity,
            phenomena=phenomena,
            abstract_tokens=abstract_tokens,
            source=source,
            description=f"{source} pattern: {' → '.join(operations)}"
        )
    
    def _detect_phenomena(self, operations: List[str]) -> List[str]:
        """Detect linguistic phenomena from operation patterns."""
        phenomena = []
        
        if operations.count("adjoin") > 1:
            phenomena.append("recursion")
        
        if "adjoin" in operations:
            phenomena.append("modification")
        
        if len(operations) > 3:
            phenomena.append("complexity")
        
        return phenomena
    
    def _detect_spinal_phenomena(self, spinal_line: str) -> List[str]:
        """Detect phenomena from LTAG-spinal format."""
        phenomena = []
        
        if "crd" in spinal_line:
            phenomena.append("coordination")
        
        if "att" in spinal_line:
            phenomena.append("attachment")
        
        return phenomena
    
    def _parse_spinal_operations(self, line: str) -> List[str]:
        """Parse operations from LTAG-spinal format."""
        operations = []
        
        # Simplified parsing - would need full LTAG-spinal parser
        if "att" in line:
            operations.append("adjoin")
        if "crd" in line:
            operations.append("coordinate")
        
        return operations
    
    def _parse_ccg_operations(self, ccg_data: str) -> List[List[str]]:
        """Parse CCG derivation operations."""
        # Simplified CCG parsing - would need full CCGbank parser
        operations = []
        
        # CCG operations like forward/backward application, composition
        if ">" in ccg_data:  # Forward application
            operations.append(["combine"])
        if "<" in ccg_data:  # Backward application  
            operations.append(["combine"])
        
        return [operations]
    
    def _map_ccg_to_tag_operations(self, ccg_ops: List[str]) -> List[str]:
        """Map CCG operations to comparable TAG operations."""
        tag_ops = []
        
        for op in ccg_ops:
            if op == "combine":
                tag_ops.append("substitute")  # Rough mapping
        
        return tag_ops
    
    def _extract_tree_template(self, tree_data: Dict) -> Optional[StructuralTemplate]:
        """Extract structural template from XTAG tree data."""
        # Simplified template extraction
        if "root" in tree_data and "children" in tree_data:
            return StructuralTemplate(
                root_category=tree_data["root"],
                is_auxiliary=tree_data.get("auxiliary", False),
                children=tree_data["children"],
                substitution_sites=[],
                foot_node_index=None,
                abstraction_level="syntactic"
            )
        
        return None
    
    def export_patterns(self, filename: Path) -> None:
        """Export extracted patterns to JSON file."""
        data = {
            "patterns": [asdict(p) for p in self.patterns],
            "templates": [asdict(t) for t in self.templates]
        }
        
        with open(filename, 'w') as f:
            json.dump(data, f, indent=2, default=str)
    
    def import_patterns(self, filename: Path) -> None:
        """Import patterns from JSON file."""
        with open(filename, 'r') as f:
            data = json.load(f)
        
        self.patterns = [
            DerivationPattern(**p) for p in data["patterns"]
        ]
        
        self.templates = [
            StructuralTemplate(**t) for t in data["templates"]
        ]


def create_comprehensive_test_suite() -> List[DerivationPattern]:
    """
    Create a comprehensive test suite combining patterns from multiple sources.
    
    Returns:
        List of test patterns covering various complexity levels and phenomena
    """
    extractor = DerivationExtractor()
    
    # Generate synthetic patterns based on known linguistic phenomena
    synthetic_patterns = [
        # Simple patterns
        DerivationPattern(
            operation_sequence=["substitute", "substitute"],
            tree_count=1,
            max_depth=1,
            adjunction_count=0,
            complexity=ComplexityLevel.SIMPLE,
            phenomena=["basic"],
            abstract_tokens=["r", "s"],
            source="synthetic",
            description="Simple transitive: R -> r s"
        ),
        
        # Moderate patterns  
        DerivationPattern(
            operation_sequence=["substitute", "adjoin", "substitute"],
            tree_count=2,
            max_depth=2,
            adjunction_count=1,
            complexity=ComplexityLevel.MODERATE,
            phenomena=["modification"],
            abstract_tokens=["r", "o", "s"],
            source="synthetic", 
            description="Modified sentence: R -> r o* s"
        ),
        
        # Complex patterns
        DerivationPattern(
            operation_sequence=["substitute", "adjoin", "adjoin", "substitute"],
            tree_count=3,
            max_depth=3,
            adjunction_count=2,
            complexity=ComplexityLevel.COMPLEX,
            phenomena=["recursion", "modification"],
            abstract_tokens=["r", "o", "o", "s"],
            source="synthetic",
            description="Double modification: R -> r o* o* s"
        ),
        
        # Advanced patterns
        DerivationPattern(
            operation_sequence=["substitute", "adjoin", "adjoin", "adjoin", "substitute", "adjoin"],
            tree_count=5,
            max_depth=4,
            adjunction_count=4,
            complexity=ComplexityLevel.ADVANCED,
            phenomena=["recursion", "coordination", "complexity"],
            abstract_tokens=["r", "o", "o", "o", "s", "o"],
            source="synthetic",
            description="Complex recursive structure with multiple modifications"
        )
    ]
    
    extractor.patterns.extend(synthetic_patterns)
    
    return extractor.patterns


# Utility functions for dataset integration
def load_tagbank_sample() -> str:
    """Load a sample TAGbank format for testing."""
    return """
0	the	DT	initial	(NP (Det the))	Det
1	cat	NN	initial	(NP (N cat))	N
2	runs	VBZ	initial	(VP (V runs))	V
3	quickly	RB	auxiliary	(VP (Adv quickly) (VP*))	Adv

0	dogs	NNS	initial	(NP (N dogs))	N
1	sleep	VBP	initial	(VP (V sleep))	V
"""


def load_ccgbank_sample() -> str:
    """Load a sample CCGbank format for testing."""
    return """
(<T S[dcl] 0 2>
  (<T S[dcl] 1 2>
    (<T NP 0 1> (<T N 1 2> (<L N/N DT DT the N_73/N_73>) (<L N NN NN cat N>)) )
    (<L (S[dcl]\\NP)/NP VBZ VBZ runs (S[dcl]\\NP_10)/NP_11>) )
  (<L (S\\S)/S RB RB quickly (S_1\\S_1)/S_2>) )
"""


if __name__ == "__main__":
    # Demo usage
    extractor = DerivationExtractor()
    
    # Create comprehensive test suite
    patterns = create_comprehensive_test_suite()
    
    print(f"Generated {len(patterns)} derivation patterns:")
    for pattern in patterns:
        print(f"  {pattern.complexity.name}: {pattern.description}")
        print(f"    Operations: {pattern.operation_sequence}")
        print(f"    Tokens: {pattern.abstract_tokens}")
        print()
    
    # Export for later use
    export_path = Path("derivation_patterns.json")
    extractor.export_patterns(export_path)
    print(f"Patterns exported to {export_path}")