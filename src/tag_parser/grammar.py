"""
Tree-Adjoining Grammar representation and management.

This module provides classes for representing TAG grammars, elementary trees,
and associated operations needed for parsing.
"""

from __future__ import annotations
from typing import List, Dict, Optional, Set, Any, Union, Tuple
from dataclasses import dataclass, field
from enum import Enum
import json

from .tree_structures import Tree, TreeIter, tree_traverse


class NodeType(Enum):
    """Types of nodes in TAG trees."""
    TERMINAL = "s"          # Terminal symbol (leaf)
    NONTERMINAL = "n"       # Non-terminal (substitution node)
    ADJUNCTION = "a"        # Adjunction node
    OPTIONAL_ADJ = "o"      # Optional adjunction node
    FOOT = "foot"           # Foot node in auxiliary trees


@dataclass
class TagNode:
    """
    Represents a node in a TAG elementary tree.
    
    Attributes:
        token: The symbol/token for this node
        node_type: Type of node (terminal, adjunction, etc.)
        optional: Whether adjunction is optional at this node
        is_foot: Whether this is a foot node
        child_index: Index for substitution/adjunction operations
    """
    token: str
    node_type: NodeType
    optional: bool = False
    is_foot: bool = False
    child_index: Optional[int] = None
    
    def __post_init__(self) -> None:
        """Validate node configuration after initialization."""
        if self.is_foot and self.node_type not in {NodeType.ADJUNCTION, NodeType.NONTERMINAL}:
            raise ValueError("Foot nodes must be adjunction or nonterminal nodes")


class ElementaryTree:
    """
    Represents a TAG elementary tree (initial or auxiliary).
    
    An elementary tree is either:
    - Initial tree: Used for substitution, has no foot node
    - Auxiliary tree: Used for adjunction, has exactly one foot node
    """
    
    def __init__(self, root_token: str, is_auxiliary: bool = False) -> None:
        """
        Initialize an elementary tree.
        
        Args:
            root_token: Token for the root node
            is_auxiliary: Whether this is an auxiliary tree
        """
        self.root_token = root_token
        self.is_auxiliary = is_auxiliary
        self.tree: Optional[Tree] = None
        self.foot_node_iter: Optional[TreeIter] = None
        self._node_count = 0
        
        # Create root node
        root_type = NodeType.ADJUNCTION if is_auxiliary else NodeType.NONTERMINAL
        root_node = TagNode(root_token, root_type)
        self.tree = Tree(root_node)
        self._node_count += 1
        
    @classmethod
    def initial(cls, root_token: str) -> ElementaryTree:
        """Create an initial tree."""
        return cls(root_token, is_auxiliary=False)
        
    @classmethod
    def auxiliary(cls, root_token: str) -> ElementaryTree:
        """Create an auxiliary tree.""" 
        return cls(root_token, is_auxiliary=True)
        
    def add_terminal(self, token: str) -> TreeIter:
        """
        Add a terminal node as a child of the current construction point.
        
        Args:
            token: Terminal symbol
            
        Returns:
            Iterator pointing to the new terminal node
        """
        terminal_node = TagNode(token, NodeType.TERMINAL)
        
        # Add to current construction point (simplified - normally would track position)
        current_iter = self.tree.get_iter()
        current_iter.add_child(terminal_node)
        self._node_count += 1
        
        return current_iter.get_child_iter(current_iter.num_children() - 1)
        
    def add_substitution_node(self, token: str, child_index: Optional[int] = None) -> TreeIter:
        """
        Add a substitution node (non-terminal that requires substitution).
        
        Args:
            token: Non-terminal symbol
            child_index: Optional child index for this substitution site
            
        Returns:
            Iterator pointing to the new substitution node
        """
        subst_node = TagNode(token, NodeType.NONTERMINAL, child_index=child_index)
        
        current_iter = self.tree.get_iter()
        current_iter.add_child(subst_node)
        self._node_count += 1
        
        return current_iter.get_child_iter(current_iter.num_children() - 1)
        
    def add_adjunction_node(self, token: str, optional: bool = False, child_index: Optional[int] = None) -> TreeIter:
        """
        Add an adjunction node (non-terminal that allows adjunction).
        
        Args:
            token: Non-terminal symbol
            optional: Whether adjunction is optional
            child_index: Optional child index for this adjunction site
            
        Returns:
            Iterator pointing to the new adjunction node
        """
        node_type = NodeType.OPTIONAL_ADJ if optional else NodeType.ADJUNCTION
        adj_node = TagNode(token, node_type, optional=optional, child_index=child_index)
        
        current_iter = self.tree.get_iter()
        current_iter.add_child(adj_node)
        self._node_count += 1
        
        return current_iter.get_child_iter(current_iter.num_children() - 1)
        
    def add_foot_node(self, token: str) -> TreeIter:
        """
        Add a foot node (only valid in auxiliary trees).
        
        Args:
            token: Must match root token for auxiliary trees
            
        Returns:
            Iterator pointing to the foot node
            
        Raises:
            ValueError: If not auxiliary tree or token doesn't match root
        """
        if not self.is_auxiliary:
            raise ValueError("Foot nodes only allowed in auxiliary trees")
            
        if token != self.root_token:
            raise ValueError(f"Foot node token '{token}' must match root token '{self.root_token}'")
            
        if self.foot_node_iter is not None:
            raise ValueError("Auxiliary tree can only have one foot node")
            
        foot_node = TagNode(token, NodeType.ADJUNCTION, is_foot=True)
        
        current_iter = self.tree.get_iter()
        current_iter.add_child(foot_node)
        self.foot_node_iter = current_iter.get_child_iter(current_iter.num_children() - 1)
        self._node_count += 1
        
        return self.foot_node_iter
        
    def validate(self) -> bool:
        """
        Validate the elementary tree structure.
        
        Returns:
            True if tree is valid
            
        Raises:
            ValueError: If tree structure is invalid
        """
        if self.is_auxiliary and self.foot_node_iter is None:
            raise ValueError("Auxiliary tree must have a foot node")
            
        if not self.is_auxiliary and self.foot_node_iter is not None:
            raise ValueError("Initial tree cannot have a foot node")
            
        return True
        
    def get_tree(self) -> Tree:
        """Get the underlying tree structure."""
        if self.tree is None:
            raise ValueError("Tree not properly initialized")
        return self.tree
        
    def get_terminals(self) -> List[str]:
        """Get all terminal symbols in this tree."""
        terminals = []
        
        def collect_terminals(iter_node: TreeIter, data: List[str]) -> List[str]:
            node = iter_node.get_element()
            if isinstance(node, TagNode) and node.node_type == NodeType.TERMINAL:
                data.append(node.token)
            return data
            
        return tree_traverse(self.tree, collect_terminals, terminals, "depth")
        
    def __str__(self) -> str:
        tree_type = "auxiliary" if self.is_auxiliary else "initial"
        return f"ElementaryTree({tree_type}, root={self.root_token}, nodes={self._node_count})"
        
    def __repr__(self) -> str:
        return self.__str__()


class TAGGrammar:
    """
    Represents a complete Tree-Adjoining Grammar.
    
    Contains elementary trees and provides operations for grammar manipulation
    and analysis.
    """
    
    def __init__(self, distinguished_symbol: str) -> None:
        """
        Initialize a TAG grammar.
        
        Args:
            distinguished_symbol: The root symbol for sentences
        """
        self.distinguished_symbol = distinguished_symbol
        self.trees: List[ElementaryTree] = []
        self.tree_ids: Dict[int, ElementaryTree] = {}
        self.terminal_symbols: Set[str] = set()
        self.nonterminal_symbols: Set[str] = set()
        self._next_tree_id = 1
        
    def add_tree(self, tree: ElementaryTree, tree_id: Optional[int] = None, description: str = "") -> int:
        """
        Add an elementary tree to the grammar.
        
        Args:
            tree: Elementary tree to add
            tree_id: Optional specific ID for the tree
            description: Optional description of the tree
            
        Returns:
            The assigned tree ID
        """
        # Validate tree
        tree.validate()
        
        # Assign ID
        if tree_id is None:
            tree_id = self._next_tree_id
            self._next_tree_id += 1
        else:
            if tree_id in self.tree_ids:
                raise ValueError(f"Tree ID {tree_id} already exists")
            if tree_id >= self._next_tree_id:
                self._next_tree_id = tree_id + 1
                
        # Add to collections
        self.trees.append(tree)
        self.tree_ids[tree_id] = tree
        
        # Update symbol sets
        self.nonterminal_symbols.add(tree.root_token)
        self.terminal_symbols.update(tree.get_terminals())
        
        return tree_id
        
    def get_tree(self, tree_id: int) -> ElementaryTree:
        """Get elementary tree by ID."""
        if tree_id not in self.tree_ids:
            raise KeyError(f"No tree with ID {tree_id}")
        return self.tree_ids[tree_id]
        
    def get_initial_trees(self) -> List[ElementaryTree]:
        """Get all initial trees."""
        return [tree for tree in self.trees if not tree.is_auxiliary]
        
    def get_auxiliary_trees(self) -> List[ElementaryTree]:
        """Get all auxiliary trees."""
        return [tree for tree in self.trees if tree.is_auxiliary]
        
    def get_trees_by_root(self, root_token: str) -> List[ElementaryTree]:
        """Get all trees with the given root token."""
        return [tree for tree in self.trees if tree.root_token == root_token]
        
    def get_initial_trees_by_root(self, root_token: str) -> List[ElementaryTree]:
        """Get initial trees with the given root token."""
        return [tree for tree in self.get_initial_trees() if tree.root_token == root_token]
        
    def get_auxiliary_trees_by_root(self, root_token: str) -> List[ElementaryTree]:
        """Get auxiliary trees with the given root token.""" 
        return [tree for tree in self.get_auxiliary_trees() if tree.root_token == root_token]
        
    def num_trees(self) -> int:
        """Get total number of elementary trees."""
        return len(self.trees)
        
    def validate_grammar(self) -> bool:
        """
        Validate the entire grammar.
        
        Returns:
            True if grammar is valid
            
        Raises:
            ValueError: If grammar has structural issues
        """
        if not self.trees:
            raise ValueError("Grammar must contain at least one elementary tree")
            
        # Check that distinguished symbol has at least one initial tree
        distinguished_initials = self.get_initial_trees_by_root(self.distinguished_symbol)
        if not distinguished_initials:
            raise ValueError(f"No initial trees found for distinguished symbol '{self.distinguished_symbol}'")
            
        # Validate all trees
        for tree in self.trees:
            tree.validate()
            
        return True
        
    def to_dict(self) -> Dict[str, Any]:
        """Convert grammar to dictionary representation."""
        return {
            "distinguished_symbol": self.distinguished_symbol,
            "num_trees": len(self.trees),
            "terminals": sorted(list(self.terminal_symbols)),
            "nonterminals": sorted(list(self.nonterminal_symbols)),
            "tree_count": {
                "initial": len(self.get_initial_trees()),
                "auxiliary": len(self.get_auxiliary_trees())
            }
        }
        
    def __str__(self) -> str:
        return f"TAGGrammar(distinguished='{self.distinguished_symbol}', trees={len(self.trees)})"
        
    def __repr__(self) -> str:
        return self.__str__()