"""
Tree data structures for the TAG parser.

Modernized version of the original tree implementation with type hints,
better naming, and improved error handling.
"""

from __future__ import annotations
from typing import Any, Optional, List, Iterator, Dict, Union, Callable
import copy


class TreeNode:
    """
    A node in a mutable tree structure.
    
    Each node contains an element and maintains parent/child relationships.
    """
    
    def __init__(self, element: Any = None, parent: Optional[TreeIter] = None) -> None:
        """
        Initialize a tree node.
        
        Args:
            element: The data stored in this node
            parent: Iterator pointing to the parent node (if any)
        """
        self.parent: Optional[TreeIter] = parent
        self.element: Any = element
        self.children: List[TreeNode] = []
        
    def num_children(self) -> int:
        """Get the number of child nodes."""
        return len(self.children)
        
    def get_element(self) -> Any:
        """Get the element stored in this node."""
        return self.element
        
    def set_element(self, element: Any) -> None:
        """Set the element stored in this node."""
        self.element = element
        
    # Original interface compatibility methods (for faithful port)
    def NumChild(self) -> int:
        """Original interface: Get the number of child nodes."""
        return self.num_children()
        
    def GetElem(self) -> Any:
        """Original interface: Get the element stored in this node."""
        return self.get_element()
        
    def SetElem(self, element: Any) -> None:
        """Original interface: Set the element stored in this node."""
        self.set_element(element)
        
    def has_parent(self) -> bool:
        """Check if this node has a parent."""
        return self.parent is not None
        
    def get_parent_iter(self) -> Optional[TreeIter]:
        """Get an iterator to the parent node."""
        return self.parent
        
    def get_child(self, index: int) -> TreeNode:
        """
        Get the child node at the given index.
        
        Args:
            index: Child index (0-based)
            
        Returns:
            The child node
            
        Raises:
            IndexError: If index is out of range
        """
        if 0 <= index < self.num_children():
            return self.children[index]
        else:
            raise IndexError(f"Child index {index} out of range [0, {self.num_children()})")
            
    def add_child(self, element: Any = None) -> None:
        """Add a new child node with the given element."""
        child = TreeNode(element, TreeIter(self))
        self.children.append(child)
        
    def remove_child(self, index: int) -> None:
        """Remove the child at the given index."""
        if 0 <= index < self.num_children():
            self.children.pop(index)
        else:
            raise IndexError(f"Child index {index} out of range")
            
    def set_child_elements(self, elements: List[Any]) -> None:
        """
        Set the children of this node to contain the given elements.
        
        All existing children are replaced.
        """
        self.children = [TreeNode(elem, TreeIter(self)) for elem in elements]
        
    def get_child_elements(self) -> List[Any]:
        """Get the elements of all child nodes."""
        return [child.element for child in self.children]
        
    def __str__(self) -> str:
        return f"TreeNode(element={self.element}, children={self.num_children()})"
        
    def __repr__(self) -> str:
        return self.__str__()


class TreeIter:
    """
    Iterator for traversing tree nodes.
    
    Provides a consistent interface for tree operations while maintaining
    references to the underlying tree structure.
    """
    
    def __init__(self, node: TreeNode) -> None:
        """
        Initialize iterator pointing to the given node.
        
        Args:
            node: The tree node to point to
        """
        if isinstance(node, TreeIter):
            self.node = node.node
        else:
            self.node = node
            
    def get_element(self) -> Any:
        """Get the element of the current node."""
        return self.node.get_element()
        
    def set_element(self, element: Any) -> None:
        """Set the element of the current node."""
        self.node.set_element(element)
        
    def num_children(self) -> int:
        """Get the number of children of the current node."""
        return self.node.num_children()
        
    # Original interface compatibility methods (for faithful port)
    def GetElem(self) -> Any:
        """Original interface: Get the element of the current node."""
        return self.get_element()
        
    def SetElem(self, element: Any) -> None:
        """Original interface: Set the element of the current node."""
        self.set_element(element)
        
    def NumChild(self) -> int:
        """Original interface: Get the number of children of the current node."""
        return self.num_children()
        
    def has_parent(self) -> bool:
        """Check if current node has a parent."""
        return self.node.has_parent()
        
    def hasParent(self) -> bool:
        """Original interface: Check if current node has a parent."""
        return self.has_parent()
        
    def get_parent_iter(self) -> Optional[TreeIter]:
        """Get iterator to parent node."""
        return self.node.get_parent_iter()
        
    def GetParentIter(self) -> Optional[TreeIter]:
        """Original interface: Get iterator to parent node."""
        return self.get_parent_iter()
        
    def get_child_iter(self, index: int) -> TreeIter:
        """
        Get iterator to child at given index.
        
        Args:
            index: Child index
            
        Returns:
            Iterator pointing to the child node
        """
        child_node = self.node.get_child(index)
        return TreeIter(child_node)
        
    def GetChildIter(self, index: int) -> TreeIter:
        """Original interface: Get iterator to child at given index."""
        return self.get_child_iter(index)
        
    def add_child(self, element: Any = None) -> None:
        """Add a child with the given element."""
        self.node.add_child(element)
        
    def children_make_room(self, target_count: int) -> None:
        """
        Ensure the current node has at least target_count children.
        
        Adds empty children as needed.
        """
        current_count = self.num_children()
        for _ in range(current_count, target_count):
            self.add_child(None)
            
    def set_child_elements(self, elements: List[Any]) -> None:
        """Set child elements, replacing existing children."""
        self.node.set_child_elements(elements)
        
    def get_child_elements(self) -> List[Any]:
        """Get elements of all children."""
        return self.node.get_child_elements()
        
    def insert_parent(self, element: Any, child_index: int = 0) -> TreeIter:
        """
        Insert a new parent node above this node.
        
        Args:
            element: Element for the new parent
            child_index: Index where this node will be placed in new parent
            
        Returns:
            Iterator pointing to the new parent
        """
        old_parent = self.node.parent
        new_parent_node = TreeNode(element, old_parent)
        new_parent_iter = TreeIter(new_parent_node)
        
        # Set up children list with empty slots
        new_parent_node.children = [TreeNode(None, new_parent_iter) for _ in range(child_index)]
        new_parent_node.children.append(self.node)
        
        # Update parent references
        self.node.parent = new_parent_iter
        
        # If old parent exists, replace this node with new parent
        if old_parent is not None:
            for i, child in enumerate(old_parent.node.children):
                if child == self.node:
                    old_parent.node.children[i] = new_parent_node
                    new_parent_node.parent = old_parent
                    break
                    
        return new_parent_iter
        
    def __eq__(self, other: object) -> bool:
        """Check if two iterators point to the same node."""
        if not isinstance(other, TreeIter):
            return False
        return self.node is other.node
        
    def __str__(self) -> str:
        return f"TreeIter -> {self.node}"
        
    def __repr__(self) -> str:
        return self.__str__()


class Tree:
    """
    Mutable tree data structure.
    
    Maintains a root node and provides operations for tree manipulation.
    """
    
    def __init__(self, root_element: Any) -> None:
        """
        Initialize tree with given root element.
        
        Args:
            root_element: Element to store in root node
        """
        self.root = TreeNode(root_element)
        
    def get_iter(self) -> TreeIter:
        """Get iterator pointing to the root node."""
        self._adjust_root()
        return TreeIter(self.root)
        
    def GetIter(self) -> TreeIter:
        """Original interface: Get iterator pointing to the root node."""
        return self.get_iter()
        
    def get_element(self) -> Any:
        """Get the root element."""
        self._adjust_root()
        return self.root.get_element()
        
    def push_root(self, element: Any) -> None:
        """
        Make a new root node with the current root as its child.
        
        Args:
            element: Element for the new root
        """
        old_root = self.root
        self.root = TreeNode(element)
        old_root.parent = TreeIter(self.root)
        self.root.children.append(old_root)
        
    def _adjust_root(self) -> None:
        """Ensure root points to the actual root (in case tree was modified)."""
        while self.root.has_parent():
            self.root = self.root.parent.node
            
    def __eq__(self, other: object) -> bool:
        """Check if two trees are equal."""
        if not isinstance(other, Tree):
            return False
        return trees_equal(self, other)
        
    def __str__(self) -> str:
        return f"Tree(root={self.root.element})"
        
    def __repr__(self) -> str:
        return self.__str__()


def trees_equal(tree1: Tree, tree2: Tree) -> bool:
    """
    Check if two trees have the same structure and elements.
    
    Args:
        tree1: First tree to compare
        tree2: Second tree to compare
        
    Returns:
        True if trees are structurally and elementally equal
    """
    def nodes_equal(iter1: TreeIter, iter2: TreeIter) -> bool:
        """Recursively compare tree nodes."""
        # Compare elements
        if iter1.get_element() != iter2.get_element():
            return False
            
        # Compare number of children
        if iter1.num_children() != iter2.num_children():
            return False
            
        # Recursively compare children
        for i in range(iter1.num_children()):
            if not nodes_equal(iter1.get_child_iter(i), iter2.get_child_iter(i)):
                return False
                
        return True
        
    return nodes_equal(tree1.get_iter(), tree2.get_iter())


def tree_copy(tree: Tree, target_iters: Optional[Union[TreeIter, List[TreeIter]]] = None) -> tuple[Tree, Union[TreeIter, List[TreeIter], None]]:
    """
    Create a deep copy of a tree.
    
    Args:
        tree: Tree to copy
        target_iters: Iterator(s) to find corresponding positions in copy
        
    Returns:
        Tuple of (copied_tree, corresponding_iters_in_copy)
    """
    root_iter = tree.get_iter()
    new_tree = Tree(root_iter.get_element())
    new_root_iter = new_tree.get_iter()
    
    # Stack for breadth-first copying
    stack_old = [root_iter]
    stack_new = [new_root_iter]
    
    # Track corresponding iterators if requested
    if target_iters is None:
        corresponding_iters = None
    elif isinstance(target_iters, list):
        corresponding_iters = [None] * len(target_iters)
    else:
        corresponding_iters = None
        
    while stack_old:
        old_iter = stack_old.pop(0)
        new_iter = stack_new.pop(0)
        
        # Copy children if any exist
        if old_iter.num_children() > 0:
            child_elements = old_iter.get_child_elements()
            new_iter.set_child_elements(child_elements)
            
            # Add children to processing stacks
            for i in range(old_iter.num_children()):
                stack_old.append(old_iter.get_child_iter(i))
                stack_new.append(new_iter.get_child_iter(i))
                
        # Track target iterators
        if isinstance(target_iters, list):
            for i, target in enumerate(target_iters):
                if target == old_iter:
                    corresponding_iters[i] = new_iter
        elif target_iters == old_iter:
            corresponding_iters = new_iter
            
    return new_tree, corresponding_iters


def tree_traverse(
    tree: Tree, 
    visit_func: Callable[[TreeIter, Any], Any],
    initial_data: Any,
    traversal_type: str = "depth"
) -> Any:
    """
    Traverse a tree and collect data using a visitor function.
    
    Args:
        tree: Tree to traverse
        visit_func: Function called on each node (iter, data) -> new_data
        initial_data: Initial data value
        traversal_type: "depth", "breadth", or "walk"
        
    Returns:
        Final accumulated data
    """
    data = copy.deepcopy(initial_data)
    
    if traversal_type == "depth":
        stack = [tree.get_iter()]
        while stack:
            iter_node = stack.pop()
            data = visit_func(iter_node, data)
            # Add children in reverse order for depth-first
            for i in range(iter_node.num_children() - 1, -1, -1):
                stack.append(iter_node.get_child_iter(i))
                
    elif traversal_type == "breadth":
        queue = [tree.get_iter()]
        while queue:
            iter_node = queue.pop(0)
            data = visit_func(iter_node, data)
            # Add children in order for breadth-first
            for i in range(iter_node.num_children()):
                queue.append(iter_node.get_child_iter(i))
                
    elif traversal_type == "walk":
        # Tree walking traversal (pre-order, post-order)
        def walk_recursive(iter_node: TreeIter, current_data: Any) -> Any:
            # Pre-order visit
            current_data = visit_func(iter_node, current_data)
            # Recurse on children
            for i in range(iter_node.num_children()):
                current_data = walk_recursive(iter_node.get_child_iter(i), current_data)
            return current_data
            
        data = walk_recursive(tree.get_iter(), data)
        
    else:
        raise ValueError(f"Unknown traversal type: {traversal_type}")
        
    return data