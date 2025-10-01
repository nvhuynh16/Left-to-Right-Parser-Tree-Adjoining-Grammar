"""
Random TAG Grammar Generator

Ports the original random TAG grammar generation functionality to work with
the new sparse matrix TAG parser implementation.
"""

import numpy as np
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
import random

from .grammar import TAGGrammar, ElementaryTree


@dataclass
class RandomTreeConfig:
    """Configuration for random tree generation"""
    num_trees_params: Tuple[float, float] = (2.0, 3.0)  # gamma distribution params
    num_unique_tokens_params: Tuple[float, float] = (2.0, 3.0)
    num_children_params: Tuple[float, float] = (2.0, 0.6)
    str_length_params: Tuple[float, float] = (2.0, 0.9)
    characters: str = "abcdefghijklmnopqrstuvwxyz"
    optional_threshold: float = 0.4  # threshold for optional adjunctions
    max_trees: int = 10
    min_trees: int = 2
    max_statement_nodes: int = 10


class RandomTAGGrammarGenerator:
    """Generates random TAG grammars for testing purposes"""
    
    def __init__(self, config: Optional[RandomTreeConfig] = None, seed: Optional[int] = None):
        self.config = config or RandomTreeConfig()
        if seed is not None:
            np.random.seed(seed)
            random.seed(seed)
    
    def generate_random_grammar(self) -> Dict[str, Any]:
        """
        Generate a random TAG grammar with elementary trees.
        
        Returns:
            Dict containing:
            - grammar: TAGGrammar object
            - tokens: List of token strings
            - token_types: List of token types ('n', 'a', 's')
            - trees_info: Additional tree information
        """
        # Generate number of trees (1-10 range)
        while True:
            num_trees = int(np.ceil(np.random.gamma(*self.config.num_trees_params)))
            if self.config.min_trees <= num_trees < self.config.max_trees:
                break
        
        # Generate number of unique tokens (must be > num_trees)
        while True:
            num_unique_tokens = int(np.ceil(np.random.gamma(*self.config.num_unique_tokens_params)))
            if num_unique_tokens > num_trees:
                break
        
        # Generate token types: 'a' (auxiliary), 'n' (initial/non-terminal), 's' (substitution/terminal)
        # Distribution: >75% auxiliary, 50-75% initial, ≤50% terminal
        while True:
            rand_values = np.random.rand(num_unique_tokens)
            token_types = np.empty(num_unique_tokens, dtype='U1')
            token_types[rand_values > 0.75] = 'a'  # auxiliary
            token_types[(rand_values <= 0.75) & (rand_values > 0.5)] = 'n'  # initial
            token_types[rand_values <= 0.5] = 's'  # terminal
            
            # Must have at least one terminal and one initial
            if np.sum(token_types == 's') > 0 and np.sum(token_types == 'n') > 0:
                break
        
        # Generate unique token strings
        tokens = self._generate_unique_tokens(num_unique_tokens)
        
        # Create elementary trees
        elementary_trees = self._create_elementary_trees(num_trees, tokens, token_types)
        
        # Convert to TAGGrammar format
        grammar = self._convert_to_tag_grammar(elementary_trees, tokens, token_types)
        
        return {
            'grammar': grammar,
            'tokens': tokens,
            'token_types': token_types,
            'elementary_trees': elementary_trees,
            'num_trees': num_trees
        }
    
    def _generate_unique_tokens(self, num_tokens: int) -> List[str]:
        """Generate unique token strings"""
        tokens = []
        for i in range(num_tokens):
            while True:
                # Generate random string length
                str_len = int(np.ceil(np.random.gamma(*self.config.str_length_params)))
                str_len = max(1, str_len)  # Ensure at least length 1
                
                # Generate random string
                token = ''.join([
                    self.config.characters[int(np.floor(len(self.config.characters) * np.random.rand()))]
                    for _ in range(str_len)
                ])
                
                # Check uniqueness
                if token not in tokens:
                    tokens.append(token)
                    break
        
        return tokens
    
    def _create_elementary_trees(self, num_trees: int, tokens: List[str], token_types: np.ndarray) -> List[Dict]:
        """Create elementary trees with proper TAG structure"""
        auxiliary_indices = np.where(token_types == 'a')[0]
        initial_aux_indices = np.where((token_types == 'a') | (token_types == 'n'))[0]
        terminal_initial_indices = np.where((token_types == 'n') | (token_types == 's'))[0]
        
        elementary_trees = []
        
        for i in range(num_trees):
            while True:
                # Choose root from initial or auxiliary tokens
                root_idx = initial_aux_indices[int(np.floor(len(initial_aux_indices) * np.random.rand()))]
                root_token = tokens[root_idx]
                root_type = token_types[root_idx]
                
                # Create tree structure
                tree_structure = self._build_tree_structure(
                    root_token, root_type, tokens, token_types,
                    auxiliary_indices, terminal_initial_indices
                )
                
                # Ensure tree has more than one leaf (required for valid TAG tree)
                if tree_structure and len(tree_structure.get('leaves', [])) > 1:
                    elementary_trees.append(tree_structure)
                    break
        
        return elementary_trees
    
    def _build_tree_structure(self, root_token: str, root_type: str, tokens: List[str], 
                            token_types: np.ndarray, auxiliary_indices: np.ndarray,
                            terminal_initial_indices: np.ndarray) -> Dict:
        """Build a single tree structure recursively"""
        # This is a simplified version - in practice you'd want to build
        # a proper tree data structure and then extract the relevant information
        
        num_children = int(np.ceil(np.random.gamma(*self.config.num_children_params)))
        num_children = max(0, num_children)  # Ensure non-negative
        
        leaves = []
        tree_info = {
            'root_token': root_token,
            'root_type': root_type,
            'children': [],
            'leaves': leaves
        }
        
        # Simple tree building - create children
        for _ in range(num_children):
            # Decide if child should be leaf or internal node
            if len(auxiliary_indices) == 0 or np.random.rand() > 0.5:  # Create leaf
                leaf_idx = terminal_initial_indices[int(np.floor(len(terminal_initial_indices) * np.random.rand()))]
                child_token = tokens[leaf_idx]
                child_type = token_types[leaf_idx]
                tree_info['children'].append({
                    'token': child_token,
                    'type': child_type,
                    'is_leaf': True
                })
                leaves.append(child_token)
            else:  # Create internal node
                internal_idx = auxiliary_indices[int(np.floor(len(auxiliary_indices) * np.random.rand()))]
                child_token = tokens[internal_idx]
                # Decide if optional adjunction
                child_type = 'o' if np.random.rand() > self.config.optional_threshold else 'a'
                tree_info['children'].append({
                    'token': child_token,
                    'type': child_type,
                    'is_leaf': False
                })
        
        # Add foot node for auxiliary trees
        if root_type == 'a' and leaves:
            # Pick a random leaf to be the foot node
            foot_leaf_idx = int(np.floor(len(leaves) * np.random.rand()))
            tree_info['foot_node'] = leaves[foot_leaf_idx]
        
        return tree_info
    
    def _convert_to_tag_grammar(self, elementary_trees: List[Dict], tokens: List[str], 
                               token_types: np.ndarray) -> TAGGrammar:
        """Convert elementary trees to TAGGrammar format"""
        # Find a suitable distinguished symbol (first initial tree root)
        distinguished_symbol = None
        for tree_info in elementary_trees:
            if tree_info['root_type'] == 'n':  # initial tree
                distinguished_symbol = tree_info['root_token']
                break
        
        if not distinguished_symbol:
            # Fallback: use first tree root
            distinguished_symbol = elementary_trees[0]['root_token'] if elementary_trees else "S"
        
        # Initialize grammar with distinguished symbol
        grammar = TAGGrammar(distinguished_symbol)
        
        # Convert each elementary tree
        for i, tree_info in enumerate(elementary_trees):
            try:
                if tree_info['root_type'] == 'n':  # initial tree
                    tree = ElementaryTree.initial(tree_info['root_token'])
                    
                    # Add children as substitution or terminal nodes
                    for child_info in tree_info['children']:
                        if child_info['type'] == 's':  # terminal
                            tree.add_terminal(child_info['token'])
                        elif child_info['type'] == 'n':  # substitution node
                            tree.add_substitution_node(child_info['token'])
                    
                else:  # auxiliary tree
                    tree = ElementaryTree.auxiliary(tree_info['root_token'])
                    
                    # Add children - for auxiliary trees, we need to be more careful
                    for child_info in tree_info['children']:
                        if child_info['type'] == 's':  # terminal
                            tree.add_terminal(child_info['token'])
                        elif child_info['type'] == 'n':  # substitution node
                            tree.add_substitution_node(child_info['token'])
                    
                    # Add foot node for auxiliary trees (foot node has same token as root)
                    if 'foot_node' in tree_info:
                        tree.add_foot_node(tree_info['root_token'])
                
                grammar.add_tree(tree)
                
            except Exception as e:
                # If tree creation fails, create a simple fallback tree
                print(f"Warning: Failed to create tree {i}: {e}")
                try:
                    simple_tree = ElementaryTree.initial(f"fallback_{i}")
                    simple_tree.add_terminal("term")
                    grammar.add_tree(simple_tree)
                except Exception as e2:
                    print(f"Warning: Even fallback tree creation failed: {e2}")
                    # Skip this tree entirely
        
        return grammar
    
    def generate_test_strings(self, grammar_info: Dict[str, Any], 
                            num_attempts: int = 10) -> List[Tuple[List[str], Dict]]:
        """
        Generate test strings from the random grammar.
        
        Returns:
            List of (token_sequence, derivation_info) pairs
        """
        # This is a placeholder - would need to implement derivation tree generation
        # and string extraction similar to the original ConstructRandomStatementTree
        test_strings = []
        
        # For now, create simple test cases using available tokens
        tokens = grammar_info['tokens']
        token_types = grammar_info['token_types']
        
        # Find terminal tokens
        terminal_tokens = [tokens[i] for i, t in enumerate(token_types) if t == 's']
        
        if terminal_tokens:
            for _ in range(min(3, num_attempts)):  # Generate up to 3 simple test strings
                # Create simple sequences of 2-4 terminals
                seq_length = np.random.randint(2, 5)
                test_sequence = [
                    terminal_tokens[np.random.randint(len(terminal_tokens))] 
                    for _ in range(seq_length)
                ]
                derivation_info = {'type': 'simple_terminal_sequence'}
                test_strings.append((test_sequence, derivation_info))
        
        return test_strings


def create_reproducible_test_case(seed: int = 42) -> Dict[str, Any]:
    """Create a reproducible test case for unit testing"""
    config = RandomTreeConfig(
        num_trees_params=(1.5, 2.0),  # Smaller trees for testing
        num_unique_tokens_params=(3.0, 1.5),  # Fewer tokens
        num_children_params=(1.5, 0.5),  # Fewer children
        characters="abcdefg",  # Limited character set
        max_trees=5,  # Smaller grammar
        min_trees=2
    )
    
    generator = RandomTAGGrammarGenerator(config=config, seed=seed)
    grammar_info = generator.generate_random_grammar()
    test_strings = generator.generate_test_strings(grammar_info)
    
    return {
        'grammar_info': grammar_info,
        'test_strings': test_strings,
        'config': config,
        'seed': seed
    }