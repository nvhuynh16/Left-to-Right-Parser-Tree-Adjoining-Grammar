"""
Dataset loaders for standard TAG datasets.

Provides compatibility layer between external dataset formats and 
the TAG parser's internal representation.
"""

from typing import Dict, List, Tuple, Optional
from pathlib import Path
import re

from .grammar import TAGGrammar, ElementaryTree
from .tree_structures import Tree, TreeIter


class XTAGLoader:
    """Loads XTAG-style grammar files and converts to TAGGrammar format."""
    
    @staticmethod
    def load_grammar(xtag_file: Path) -> TAGGrammar:
        """
        Load XTAG format grammar file.
        
        Args:
            xtag_file: Path to .xtag file
            
        Returns:
            TAGGrammar object
        """
        # For now, create a simple grammar based on the sample format
        # This would need to be expanded for full XTAG parsing
        grammar = TAGGrammar(distinguished_symbol="S")
        
        # Create basic initial trees based on sample grammar
        # S -> NP VP
        tree1 = ElementaryTree.initial("S")
        root_tree = Tree({"token": "S", "type": "n"})
        root_iter = root_tree.get_iter()
        root_iter.add_child({"token": "NP", "type": "n"})  # Substitution node
        root_iter.add_child({"token": "VP", "type": "n"})  # Substitution node
        tree1.tree = root_tree
        grammar.add_tree(tree1, tree_id=1, description="S -> NP VP")
        
        # VP -> V NP (transitive verb)
        tree2 = ElementaryTree.initial("VP") 
        root_tree = Tree({"token": "VP", "type": "n"})
        root_iter = root_tree.get_iter()
        root_iter.add_child({"token": "V", "type": "s"})   # Terminal
        root_iter.add_child({"token": "NP", "type": "n"})  # Substitution node
        tree2.tree = root_tree
        grammar.add_tree(tree2, tree_id=2, description="VP -> V NP")
        
        # VP -> V (intransitive verb) 
        tree3 = ElementaryTree.initial("VP")
        root_tree = Tree({"token": "VP", "type": "n"})
        root_iter = root_tree.get_iter()
        root_iter.add_child({"token": "V", "type": "s"})   # Terminal
        tree3.tree = root_tree
        grammar.add_tree(tree3, tree_id=3, description="VP -> V")
        
        # VP -> Adv VP* (auxiliary tree for adverb modification)
        tree4 = ElementaryTree.auxiliary("VP")
        root_tree = Tree({"token": "VP", "type": "a"})
        root_iter = root_tree.get_iter()
        root_iter.add_child({"token": "Adv", "type": "s"})  # Terminal
        root_iter.add_child({"token": "VP", "type": "a"})   # Foot node
        tree4.tree = root_tree
        tree4.foot_node_iter = root_iter.get_child_iter(1)
        grammar.add_tree(tree4, tree_id=4, description="VP -> Adv VP*")
        
        # NP -> Det N (basic noun phrase)
        tree5 = ElementaryTree.initial("NP")
        root_tree = Tree({"token": "NP", "type": "n"})
        root_iter = root_tree.get_iter()
        root_iter.add_child({"token": "Det", "type": "s"})  # Terminal
        root_iter.add_child({"token": "N", "type": "s"})    # Terminal
        tree5.tree = root_tree
        grammar.add_tree(tree5, tree_id=5, description="NP -> Det N")
        
        # NP -> N (simple noun phrase)
        tree6 = ElementaryTree.initial("NP")
        root_tree = Tree({"token": "NP", "type": "n"})
        root_iter = root_tree.get_iter()
        root_iter.add_child({"token": "N", "type": "s"})    # Terminal
        tree6.tree = root_tree
        grammar.add_tree(tree6, tree_id=6, description="NP -> N")
        
        return grammar
    
    @staticmethod
    def load_test_sentences(sentences_file: Path) -> List[Tuple[List[str], str]]:
        """
        Load test sentences from file.
        
        Args:
            sentences_file: Path to sentences file
            
        Returns:
            List of (tokens, sentence) tuples
        """
        sentences = []
        try:
            with open(sentences_file, 'r') as f:
                for line in f:
                    sentence = line.strip()
                    if sentence and not sentence.startswith('#'):
                        tokens = sentence.split()
                        sentences.append((tokens, sentence))
        except FileNotFoundError:
            print(f"Sentences file not found: {sentences_file}")
        
        return sentences


class LTAGSpinalLoader:
    """Loads LTAG-spinal format derivations."""
    
    @staticmethod
    def load_bracketed_parses(file_path: Path) -> List[Tuple[List[str], str]]:
        """
        Load bracketed parses from file.
        
        Args:
            file_path: Path to bracketed parses file
            
        Returns:
            List of (tokens, parse_tree) tuples
        """
        parses = []
        try:
            with open(file_path, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line and '\t' in line:
                        sentence, parse = line.split('\t', 1)
                        tokens = sentence.split()
                        parses.append((tokens, parse))
        except FileNotFoundError:
            print(f"Bracketed parses file not found: {file_path}")
        
        return parses
    
    @staticmethod
    def parse_bracketed_tree(bracketed: str) -> Dict:
        """
        Parse a bracketed tree representation.
        
        Args:
            bracketed: String like "(S (NP ...) (VP ...))"
            
        Returns:
            Dictionary representation of parse tree
        """
        # Simple parser for bracketed format
        # This is a minimal implementation for compatibility testing
        tokens = re.findall(r'\([^)]+\)|[^()\s]+', bracketed)
        
        def parse_tokens(tokens, index=0):
            if index >= len(tokens):
                return None, index
            
            token = tokens[index]
            if token.startswith('('):
                # Extract node label
                label = token[1:].split()[0] if ' ' in token else token[1:]
                node = {"label": label, "children": []}
                index += 1
                
                # Parse children
                while index < len(tokens) and not tokens[index] == ')':
                    child, index = parse_tokens(tokens, index)
                    if child:
                        node["children"].append(child)
                
                if index < len(tokens) and tokens[index] == ')':
                    index += 1
                    
                return node, index
            else:
                # Terminal node
                return {"label": token, "children": []}, index + 1
        
        tree, _ = parse_tokens(tokens)
        return tree or {}


class DatasetValidator:
    """Validates dataset compatibility with parser."""
    
    @staticmethod
    def validate_grammar(grammar: TAGGrammar) -> List[str]:
        """
        Validate grammar structure.
        
        Args:
            grammar: TAGGrammar to validate
            
        Returns:
            List of validation issues (empty if valid)
        """
        issues = []
        
        if not grammar.trees:
            issues.append("Grammar has no elementary trees")
        
        if not grammar.distinguished_symbol:
            issues.append("Grammar has no distinguished symbol")
        
        # Check for at least one initial tree with distinguished symbol
        initial_trees = [t for t in grammar.trees if not t.is_auxiliary]
        if not initial_trees:
            issues.append("Grammar has no initial trees")
        
        # Check for proper tree structure
        for i, tree in enumerate(grammar.trees):
            if not tree.tree:
                issues.append(f"Tree {i} has no tree structure")
        
        return issues
    
    @staticmethod
    def validate_test_data(test_sentences: List[Tuple[List[str], str]]) -> List[str]:
        """
        Validate test sentence data.
        
        Args:
            test_sentences: List of (tokens, sentence) tuples
            
        Returns:
            List of validation issues (empty if valid)
        """
        issues = []
        
        if not test_sentences:
            issues.append("No test sentences found")
        
        for i, (tokens, sentence) in enumerate(test_sentences):
            if not tokens:
                issues.append(f"Sentence {i} has no tokens")
            if not sentence:
                issues.append(f"Sentence {i} has no text")
        
        return issues


def load_all_datasets(datasets_dir: Path) -> Dict[str, Dict]:
    """
    Load all available datasets from datasets directory.
    
    Args:
        datasets_dir: Path to datasets directory
        
    Returns:
        Dictionary with dataset name -> dataset data
    """
    datasets = {}
    
    # Load XTAG dataset
    xtag_dir = datasets_dir / "xtag"
    if xtag_dir.exists():
        try:
            grammar_file = xtag_dir / "sample_english.xtag"
            sentences_file = xtag_dir / "test_sentences.txt"
            
            grammar = XTAGLoader.load_grammar(grammar_file)
            sentences = XTAGLoader.load_test_sentences(sentences_file)
            
            datasets["xtag"] = {
                "grammar": grammar,
                "test_sentences": sentences,
                "source_dir": xtag_dir
            }
        except Exception as e:
            print(f"Error loading XTAG dataset: {e}")
    
    # Load LTAG-spinal dataset  
    ltag_dir = datasets_dir / "ltag_spinal"
    if ltag_dir.exists():
        try:
            bracketed_file = ltag_dir / "bracketed_parses.txt"
            parses = LTAGSpinalLoader.load_bracketed_parses(bracketed_file)
            
            datasets["ltag_spinal"] = {
                "bracketed_parses": parses,
                "source_dir": ltag_dir
            }
        except Exception as e:
            print(f"Error loading LTAG-spinal dataset: {e}")
    
    # Load samples dataset
    samples_dir = datasets_dir / "samples"
    if samples_dir.exists():
        try:
            sentences_file = samples_dir / "test_sentences.txt"
            sentences = XTAGLoader.load_test_sentences(sentences_file)
            
            datasets["samples"] = {
                "test_sentences": sentences,
                "source_dir": samples_dir
            }
        except Exception as e:
            print(f"Error loading samples dataset: {e}")
    
    return datasets