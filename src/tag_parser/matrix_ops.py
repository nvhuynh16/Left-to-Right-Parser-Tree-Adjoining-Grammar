"""
Sparse matrix operations for TAG parsing.

This module implements the core sparse matrix operations from the original
research, modernized with type hints and improved structure.
"""

from __future__ import annotations
from typing import List, Dict, Optional, Tuple, Any, Union
import numpy as np
from scipy import sparse
from scipy.sparse import csc_matrix, identity
from scipy.sparse.linalg import inv
import warnings

from .tree_structures import Tree, TreeIter, tree_traverse


def conditional_path(a0: np.ndarray, A: np.ndarray, count: np.ndarray) -> np.ndarray:
    """
    Compute conditional path matrix for tree reachability analysis.
    
    This implements the condPath function from the original algorithm,
    determining which auxiliary trees can be reached.
    
    Args:
        a0: Initial reachability vector
        A: Transition matrix between auxiliary trees  
        count: Count of unique tokens for normalization
        
    Returns:
        Boolean array indicating reachable auxiliary trees
    """
    # Convert to sparse if needed
    if not sparse.issparse(A):
        A = sparse.csc_matrix(A)
        
    n = len(a0)
    if n == 0:
        return np.array([], dtype=bool)
        
    # Use iterative approach for better numerical stability
    x = a0.copy()
    prev_x = np.zeros_like(x)
    
    max_iterations = 100
    tolerance = 1e-10
    
    for iteration in range(max_iterations):
        prev_x = x.copy()
        
        # Matrix-vector multiplication: x = a0 + A @ x
        if A.nnz > 0:  # Only multiply if A has non-zero elements
            x = a0 + A.dot(x)
        else:
            x = a0.copy()
            
        # Check for convergence
        if np.allclose(x, prev_x, atol=tolerance):
            break
    else:
        warnings.warn(f"Conditional path did not converge after {max_iterations} iterations")
    
    # Return boolean indicator of reachability
    return x > tolerance


def construct_transition_matrices(
    labels: List[Dict[str, Any]], 
    tree_info: Dict[str, Any]
) -> Tuple[sparse.csc_matrix, sparse.csc_matrix]:
    """
    Construct I (identity transitions) and E (epsilon transitions) matrices.
    
    Args:
        labels: List of label dictionaries containing node and side information
        tree_info: Dictionary containing tree structure information
        
    Returns:
        Tuple of (I_matrix, E_matrix) as sparse CSC matrices
    """
    numlabel = len(labels)
    if numlabel == 0:
        return sparse.csc_matrix((0, 0)), sparse.csc_matrix((0, 0))
    
    # Extract information from tree_info
    NN = tree_info['NN']  # Cumulative label counts
    zeroNN = tree_info['zeroNN']  # Zero-indexed cumulative counts
    token_array = tree_info['token']  # Token array
    type_array = tree_info['type']  # Type array
    is_bar_E_A = tree_info['is_bar_E_A']  # Reachable auxiliary trees
    not_short_E_A = tree_info['not_short_E_A']  # Non-short auxiliary trees
    is_leaf_adj = tree_info['is_leaf_adj']  # Leaf adjunction indicators
    foot_indices = tree_info['foot_indices']  # Foot node indices
    
    # Initialize sparse matrix builders
    I_rows, I_cols = [], []
    E_rows, E_cols = [], []
    
    # Process each tree's labels
    tree_count = len(NN)
    for i in range(tree_count):
        start_idx = zeroNN[i]
        end_idx = zeroNN[i + 1] if i + 1 < len(zeroNN) else numlabel
        tree_labels = labels[start_idx:end_idx]
        
        # Process each label in the tree (except the last one)
        for j in range(len(tree_labels) - 1):
            current_idx = start_idx + j
            label = tree_labels[j]
            side = label['side']
            node_type = type_array[current_idx] if current_idx < len(type_array) else 's'
            current_token = token_array[current_idx] if current_idx < len(token_array) else ''
            
            if side == 'L':
                if node_type == 'a':  # Adjunction node
                    # Check for reachable auxiliary trees
                    matching_trees = np.where(
                        is_bar_E_A & 
                        (type_array[NN - 1] == 'a') & 
                        (token_array[NN - 1] == current_token)
                    )[0]
                    
                    if len(matching_trees) > 0:
                        I_rows.append(current_idx)
                        I_cols.append(current_idx + 1)
                    else:
                        I_rows.append(current_idx)
                        I_cols.append(current_idx)
                    
                    # Add epsilon transitions
                    epsilon_trees = np.where(
                        not_short_E_A & 
                        (type_array[NN - 1] == 'a') & 
                        (token_array[NN - 1] == current_token)
                    )[0]
                    
                    for k in epsilon_trees:
                        E_rows.append(current_idx)
                        E_cols.append(zeroNN[k])
                        
                elif node_type == 'o':  # Optional adjunction
                    I_rows.append(current_idx)
                    I_cols.append(current_idx + 1)
                    
                    # Add epsilon transitions for optional adjunction
                    epsilon_trees = np.where(
                        not_short_E_A & 
                        (type_array[NN - 1] == 'a') & 
                        (token_array[NN - 1] == current_token)
                    )[0]
                    
                    for k in epsilon_trees:
                        E_rows.append(current_idx)
                        E_cols.append(zeroNN[k])
                        
            elif side == 'M':
                I_rows.append(current_idx)
                I_cols.append(current_idx)
                
                if node_type == 'n':  # Substitution node
                    # Add epsilon transitions for substitution
                    epsilon_trees = np.where(
                        not_short_E_A & 
                        (type_array[NN - 1] == 'n') & 
                        (token_array[NN - 1] == current_token)
                    )[0]
                    
                    for k in epsilon_trees:
                        E_rows.append(current_idx)
                        E_cols.append(zeroNN[k])
                        
            elif side == 'R':
                if node_type == 'a':  # Adjunction node right side
                    I_rows.append(current_idx)
                    I_cols.append(current_idx)
                    
                    # Add epsilon transitions to foot nodes
                    if len(foot_indices) > 0:
                        matching_foot = np.where(
                            is_bar_E_A[is_leaf_adj] & 
                            (token_array[foot_indices] == current_token)
                        )[0]
                        
                        for k in matching_foot:
                            E_rows.append(current_idx)
                            E_cols.append(foot_indices[k] + 1)
                            
                elif node_type == 'o':  # Optional adjunction right side
                    I_rows.append(current_idx)
                    I_cols.append(current_idx + 1)
                    
                    # Add epsilon transitions to foot nodes
                    if len(foot_indices) > 0:
                        matching_foot = np.where(
                            is_bar_E_A[is_leaf_adj] & 
                            (token_array[foot_indices] == current_token)
                        )[0]
                        
                        for k in matching_foot:
                            E_rows.append(current_idx)
                            E_cols.append(foot_indices[k] + 1)
    
    # Construct sparse matrices
    if len(I_rows) > 0:
        I_matrix = sparse.csc_matrix(
            (np.ones(len(I_rows)), (I_rows, I_cols)), 
            shape=(numlabel, numlabel)
        )
    else:
        I_matrix = sparse.csc_matrix((numlabel, numlabel))
        
    if len(E_rows) > 0:
        E_matrix = sparse.csc_matrix(
            (np.ones(len(E_rows)), (E_rows, E_cols)), 
            shape=(numlabel, numlabel)
        )
    else:
        E_matrix = sparse.csc_matrix((numlabel, numlabel))
    
    return I_matrix, E_matrix


def compute_parsing_matrix(
    I_matrix: sparse.csc_matrix, 
    E_matrix: sparse.csc_matrix
) -> sparse.csc_matrix:
    """
    Compute the main parsing matrix N = (I - E)^(-1).
    
    This is the core operation that enables efficient parsing through
    sparse matrix operations.
    
    Args:
        I_matrix: Identity transition matrix
        E_matrix: Epsilon transition matrix
        
    Returns:
        Parsing matrix N as sparse CSC matrix
    """
    if I_matrix.shape[0] == 0:
        return sparse.csc_matrix((0, 0))
    
    # Compute I - E
    Eye = sparse.identity(I_matrix.shape[0], format='csc')
    diff_matrix = Eye - E_matrix
    
    try:
        # Compute inverse using sparse solver
        N_matrix = inv(diff_matrix)
        
        # Ensure result is in CSC format
        if not sparse.isspmatrix_csc(N_matrix):
            N_matrix = N_matrix.tocsc()
            
        return N_matrix
        
    except sparse.linalg.MatrixRankWarning:
        warnings.warn("Matrix may be singular, using pseudo-inverse")
        # Fallback to dense computation for problematic cases
        dense_diff = diff_matrix.toarray()
        try:
            dense_inv = np.linalg.inv(dense_diff)
            return sparse.csc_matrix(dense_inv)
        except np.linalg.LinAlgError:
            # Use pseudo-inverse as last resort
            dense_pinv = np.linalg.pinv(dense_diff)
            return sparse.csc_matrix(dense_pinv)


def matrix_vector_multiply(
    matrix: sparse.csc_matrix, 
    vector: Union[np.ndarray, List[float]]
) -> np.ndarray:
    """
    Optimized sparse matrix-vector multiplication.
    
    Args:
        matrix: Sparse matrix
        vector: Input vector
        
    Returns:
        Result vector as numpy array
    """
    if not isinstance(vector, np.ndarray):
        vector = np.array(vector)
        
    if matrix.shape[1] != len(vector):
        raise ValueError(f"Matrix column count {matrix.shape[1]} != vector length {len(vector)}")
    
    return matrix.dot(vector)


def find_nonzero_indices(vector: np.ndarray, threshold: float = 1e-10) -> np.ndarray:
    """
    Find indices of non-zero elements in vector.
    
    Args:
        vector: Input vector
        threshold: Threshold below which values are considered zero
        
    Returns:
        Array of indices where vector has non-zero values
    """
    return np.where(np.abs(vector) > threshold)[0]