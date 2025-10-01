"""
Mini-grammar from the research paper for comprehensive testing.

This module contains the 10-tree grammar used throughout the paper
to demonstrate all possible TAG parsing scenarios.
"""

from typing import Dict, List, Tuple
from tag_parser.grammar import TAGGrammar, ElementaryTree


def create_paper_mini_grammar() -> TAGGrammar:
    """
    Creates the mini-grammar from the paper with 10 elementary trees.
    
    Trees are constructed to exactly match the paper's specification:
    - Tree 1 (aux): a → o a* R o
    - Tree 2 (aux): R → o R*
    - Tree 3 (aux): o → o o* r a  
    - Tree 4 (init): R → a o r o s a
    - Tree 5 (init): R → r s
    - Tree 6 (aux): a → r a a* a
    - Tree 7 (aux): a → a* a s a
    - Tree 8 (aux): a → s a*
    - Tree 9 (aux): a → o a* o a R a
    - Tree 10 (aux): a → a o r a* o
    
    Grammar specification:
    - Terminals: {"r", "s"} 
    - Distinguished symbol: "R"
    - 8 Auxiliary trees (1,2,3,6,7,8,9,10)
    - 2 Initial trees (4,5)
    
    Returns:
        TAGGrammar: The complete mini-grammar for testing
    """
    from tag_parser.tree_structures import Tree, TreeIter
    grammar = TAGGrammar(distinguished_symbol="R")
    
    # Tree 1: a → o a* R o (auxiliary)
    # Creates an action that embeds a sentence between optional elements
    tree1 = ElementaryTree.auxiliary("a")
    # Using a Tree structure to properly represent the tree
    root_tree = Tree({"token": "a", "type": "a"})
    root_iter = root_tree.get_iter()
    root_iter.add_child({"token": "o", "type": "o"})      # Optional element
    root_iter.add_child({"token": "a", "type": "a"})      # FOOT NODE (marked as foot)
    root_iter.add_child({"token": "R", "type": "n"})      # Substitution node
    root_iter.add_child({"token": "o", "type": "o"})      # Optional element
    tree1.tree = root_tree
    tree1.foot_node_iter = root_iter.get_child_iter(1)  # Mark as foot node
    grammar.add_tree(tree1, tree_id=1)
    
    # Tree 2: R → o R* (auxiliary)
    # Adds optional modifier to sentence
    tree2 = ElementaryTree.auxiliary("R")
    root_tree = Tree({"token": "R", "type": "a"})
    root_iter = root_tree.get_iter()
    root_iter.add_child({"token": "o", "type": "o"})      # Optional element
    root_iter.add_child({"token": "R", "type": "a"})      # FOOT NODE
    tree2.tree = root_tree
    tree2.foot_node_iter = root_iter.get_child_iter(1)
    grammar.add_tree(tree2, tree_id=2)
    
    # Tree 3: o → o o* r a (auxiliary)
    # Optional element with reading terminal
    tree3 = ElementaryTree.auxiliary("o")
    root_tree = Tree({"token": "o", "type": "o"})
    root_iter = root_tree.get_iter()
    root_iter.add_child({"token": "o", "type": "o"})      # Optional element
    root_iter.add_child({"token": "o", "type": "o"})      # FOOT NODE
    root_iter.add_child({"token": "r", "type": "s"})      # Terminal
    root_iter.add_child({"token": "a", "type": "a"})      # Action element
    tree3.tree = root_tree
    tree3.foot_node_iter = root_iter.get_child_iter(1)
    grammar.add_tree(tree3, tree_id=3)
    
    # Tree 4: R → a o r o s a (initial)
    # Main sentence structure
    tree4 = ElementaryTree.initial("R")
    root_tree = Tree({"token": "R", "type": "n"})
    root_iter = root_tree.get_iter()
    root_iter.add_child({"token": "a", "type": "a"})      # Action
    root_iter.add_child({"token": "o", "type": "o"})      # Optional
    root_iter.add_child({"token": "r", "type": "s"})      # Terminal
    root_iter.add_child({"token": "o", "type": "o"})      # Optional
    root_iter.add_child({"token": "s", "type": "s"})      # Terminal
    root_iter.add_child({"token": "a", "type": "a"})      # Action
    tree4.tree = root_tree
    grammar.add_tree(tree4, tree_id=4)
    
    # Tree 5: R → r s (initial)
    # Simple sentence
    tree5 = ElementaryTree.initial("R")
    root_tree = Tree({"token": "R", "type": "n"})
    root_iter = root_tree.get_iter()
    root_iter.add_child({"token": "r", "type": "s"})      # Terminal
    root_iter.add_child({"token": "s", "type": "s"})      # Terminal
    tree5.tree = root_tree
    grammar.add_tree(tree5, tree_id=5)
    
    # Tree 6: a → r a a* a (auxiliary)
    # Action with reading terminal
    tree6 = ElementaryTree.auxiliary("a")
    root_tree = Tree({"token": "a", "type": "a"})
    root_iter = root_tree.get_iter()
    root_iter.add_child({"token": "r", "type": "s"})      # Terminal
    root_iter.add_child({"token": "a", "type": "a"})      # Action
    root_iter.add_child({"token": "a", "type": "a"})      # FOOT NODE
    root_iter.add_child({"token": "a", "type": "a"})      # Action
    tree6.tree = root_tree
    tree6.foot_node_iter = root_iter.get_child_iter(2)
    grammar.add_tree(tree6, tree_id=6)
    
    # Tree 7: a → a* a s a (auxiliary)
    # Action with subject terminal
    tree7 = ElementaryTree.auxiliary("a")
    root_tree = Tree({"token": "a", "type": "a"})
    root_iter = root_tree.get_iter()
    root_iter.add_child({"token": "a", "type": "a"})      # FOOT NODE
    root_iter.add_child({"token": "a", "type": "a"})      # Action
    root_iter.add_child({"token": "s", "type": "s"})      # Terminal
    root_iter.add_child({"token": "a", "type": "a"})      # Action
    tree7.tree = root_tree
    tree7.foot_node_iter = root_iter.get_child_iter(0)
    grammar.add_tree(tree7, tree_id=7)
    
    # Tree 8: a → s a* (auxiliary)
    # Simple action with subject
    tree8 = ElementaryTree.auxiliary("a")
    root_tree = Tree({"token": "a", "type": "a"})
    root_iter = root_tree.get_iter()
    root_iter.add_child({"token": "s", "type": "s"})      # Terminal
    root_iter.add_child({"token": "a", "type": "a"})      # FOOT NODE
    tree8.tree = root_tree
    tree8.foot_node_iter = root_iter.get_child_iter(1)
    grammar.add_tree(tree8, tree_id=8)
    
    # Tree 9: a → o a* o a R a (auxiliary)
    # Complex action structure
    tree9 = ElementaryTree.auxiliary("a")
    root_tree = Tree({"token": "a", "type": "a"})
    root_iter = root_tree.get_iter()
    root_iter.add_child({"token": "o", "type": "o"})      # Optional
    root_iter.add_child({"token": "a", "type": "a"})      # FOOT NODE
    root_iter.add_child({"token": "o", "type": "o"})      # Optional
    root_iter.add_child({"token": "a", "type": "a"})      # Action
    root_iter.add_child({"token": "R", "type": "n"})      # Substitution
    root_iter.add_child({"token": "a", "type": "a"})      # Action
    tree9.tree = root_tree
    tree9.foot_node_iter = root_iter.get_child_iter(1)
    grammar.add_tree(tree9, tree_id=9)
    
    # Tree 10: a → a o r a* o (auxiliary)
    # Action with reading and optionals
    tree10 = ElementaryTree.auxiliary("a")
    root_tree = Tree({"token": "a", "type": "a"})
    root_iter = root_tree.get_iter()
    root_iter.add_child({"token": "a", "type": "a"})      # Action
    root_iter.add_child({"token": "o", "type": "o"})      # Optional
    root_iter.add_child({"token": "r", "type": "s"})      # Terminal
    root_iter.add_child({"token": "a", "type": "a"})      # FOOT NODE
    root_iter.add_child({"token": "o", "type": "o"})      # Optional
    tree10.tree = root_tree
    tree10.foot_node_iter = root_iter.get_child_iter(3)
    grammar.add_tree(tree10, tree_id=10)
    
    return grammar


def get_paper_test_cases() -> List[Tuple[str, str]]:
    """
    Returns test cases from the paper.
    
    Returns:
        List of (input_string, description) tuples for testing
    """
    return [
        ("rrrsssrs", "Main example from paper - demonstrates complex parsing"),
        ("rs", "Simple case using tree 5"),
        ("rrs", "Uses tree 4 with one adjunction"),  
        ("rrrs", "Multiple adjunctions on tree 4"),
        ("srs", "Adjunction with terminal 's'"),
        ("rss", "Different adjunction pattern"),
    ]


def get_label_mapping() -> Dict[int, Tuple[str, str]]:
    """
    Returns the label mapping from the paper's Table 1.
    
    Maps label numbers to (node_token, side) pairs.
    Format: label_id -> (token, side) where side is 'L', 'M', or 'R'
    
    Returns:
        Dictionary mapping label IDs to (token, side) tuples
    """
    return {
        # Tree 1
        1: ("a", "L"), 2: ("o", "M"), 3: ("a", "R"), 4: ("R", "M"), 5: ("o", "R"),
        
        # Tree 2  
        6: ("R", "M"), 7: ("o", "M"), 8: ("o", "R"),
        
        # Tree 3
        9: ("o", "L"), 10: ("a", "M"), 11: ("o", "R"), 12: ("r", "M"), 13: ("a", "R"),
        
        # Tree 4
        14: ("a", "L"), 15: ("o", "L"), 16: ("r", "M"), 17: ("o", "R"), 
        18: ("s", "M"), 19: ("a", "R"), 20: ("R", "R"),
        
        # Tree 5
        21: ("r", "M"), 22: ("s", "M"), 23: ("R", "R"),
        
        # Tree 6
        24: ("r", "M"), 25: ("a", "L"), 26: ("a", "M"), 27: ("a", "R"), 28: ("a", "R"),
        
        # Tree 7  
        29: ("a", "M"), 30: ("a", "L"), 31: ("s", "M"), 32: ("a", "R"), 33: ("a", "R"),
        
        # Tree 8
        34: ("s", "M"), 35: ("a", "M"), 36: ("a", "R"),
        
        # Tree 9
        37: ("o", "L"), 38: ("a", "M"), 39: ("o", "R"), 40: ("a", "L"), 
        41: ("R", "M"), 42: ("a", "R"), 43: ("a", "R"),
        
        # Tree 10
        44: ("a", "L"), 45: ("o", "M"), 46: ("r", "M"), 47: ("a", "R"), 48: ("o", "R"),
    }


def get_child_index_mapping() -> Dict[int, int]:
    """
    Returns the child index mapping from the paper's Table 2.
    
    Only includes non-zero child indices for substitution and adjunction nodes.
    
    Returns:
        Dictionary mapping label IDs to child indices
    """  
    return {
        1: 0, 3: 1, 4: 1, 6: 0, 9: 0, 11: 1, 14: 0,
        15: 0, 17: 1, 19: 2, 25: 0, 27: 1, 30: 0, 
        32: 1, 37: 0, 39: 1, 40: 2, 42: 3, 44: 0, 
        45: 0, 47: 1, 48: 2
    }


# Example usage and validation
if __name__ == "__main__":
    # Create the grammar
    grammar = create_paper_mini_grammar()
    print(f"Created grammar with {len(grammar.trees)} elementary trees")
    
    # Show test cases
    test_cases = get_paper_test_cases()
    print(f"\nAvailable test cases:")
    for i, (test_string, description) in enumerate(test_cases, 1):
        print(f"  {i}. '{test_string}' - {description}")
        
    # Display label information
    labels = get_label_mapping() 
    print(f"\nGrammar uses {len(labels)} parsing labels")
    print("Sample labels:", dict(list(labels.items())[:5]))