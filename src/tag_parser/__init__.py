"""
Tree-Adjoining Grammar Parser with Sparse Matrix Operations

A modern Python implementation of a generalized left-to-right (GLR) parser
for Tree-Adjoining Grammars using efficient sparse matrix operations.
"""

__version__ = "0.1.0"
__author__ = "Nen Huynh"
__email__ = "nvhuynh16@gmail.com"

from .parser import TreeAdjoiningGrammarParser
from .full_parser import FullTAGParser
from .advanced_parser import AdvancedTAGParser
from .grammar import TAGGrammar, ElementaryTree
from .tree_structures import Tree, TreeNode, TreeIter

__all__ = [
    "TreeAdjoiningGrammarParser",  # Simplified parser
    "FullTAGParser",              # Full sparse matrix parser
    "AdvancedTAGParser",          # Adaptive parser with fallback
    "TAGGrammar", 
    "ElementaryTree",
    "Tree",
    "TreeNode", 
    "TreeIter"
]