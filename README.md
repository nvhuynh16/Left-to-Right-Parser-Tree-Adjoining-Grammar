# TAG Parser: Sparse Matrix-Based Tree-Adjoining Grammar Parser

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![MIT License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

A modern Python implementation of a **novel generalized left-to-right (GLR) parser** for Tree-Adjoining Grammars (TAG) using efficient sparse matrix operations. This project demonstrates advanced algorithmic thinking by converting complex parsing operations into optimized linear algebra computations.

## Overview

Tree-Adjoining Grammars are powerful linguistic formalisms used in natural language processing to model complex syntactic structures. This parser introduces a **novel approach** (US Patent [US20190286695A1](https://patents.google.com/patent/US20190286695A1)) that reformulates TAG parsing as sparse matrix operations, enabling:

- **Efficient computation** through optimized linear algebra
- **Parallelization potential** via GPU-friendly matrix operations
- **Mathematical rigor** with numerically stable algorithms
- **O(M²|G|²) complexity** for unambiguous grammars

## Key Features

- **🔬 Novel Algorithm**: First TAG parser to use sparse matrix operations as the core computational primitive
- **⚡ High Performance**: Leverages SciPy's optimized sparse matrix implementations
- **🎯 Extensively Tested**: Validated with 22+ million randomly generated test cases
- **🔧 Modern Python**: Type hints throughout, comprehensive docstrings, clean architecture
- **📊 Benchmarked**: Tested against standard datasets (XTAG, Penn Treebank)
- **📚 Research-Grade**: Implementation faithful to theoretical foundations

## Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/NenH/tag-parser.git
cd tag-parser

# Install the package
pip install -e .

# Or install with development dependencies
pip install -e ".[dev]"
```

### Basic Usage

```python
from tag_parser import TreeAdjoiningGrammarParser, TAGGrammar

# Create a simple grammar
grammar = TAGGrammar(distinguished_symbol="S")

# Add elementary trees (initial tree: S -> NP VP)
tree = grammar.create_initial_tree("S")
tree.add_child("NP", is_substitution_node=True)
tree.add_child("VP", is_substitution_node=True)

# Parse input
parser = TreeAdjoiningGrammarParser(grammar, distinguished_symbol="S")
success = parser.input("token")
parse_trees = parser.get_parse_trees()
```

### Demo Examples

See the implementation in action:

```bash
# Run the full demonstration
python demo_full_parser.py

# Run tests
pytest tests/
```

## Project Structure

```
tag-parser/
├── src/tag_parser/          # Core implementation
│   ├── parser.py            # Main simplified parser
│   ├── full_parser.py       # Complete sparse matrix implementation
│   ├── advanced_parser.py   # Adaptive parser with fallback strategies
│   ├── grammar.py           # TAG grammar representation
│   ├── tree_structures.py   # Tree data structures
│   ├── matrix_ops.py        # Sparse matrix operations
│   └── random_grammar_generator.py  # Comprehensive testing framework
├── tests/                   # Comprehensive test suite
│   ├── test_parser.py       # Core parsing tests
│   ├── test_grammar.py      # Grammar validation tests
│   ├── test_random_grammar_generation.py  # 22M+ random test cases
│   └── data/                # Test grammars and datasets
├── benchmarks/              # Performance benchmarks and dataset tests
├── docs/                    # Documentation
└── examples/                # Usage examples
```

## Algorithm Innovation

### Traditional Approach
Traditional TAG parsers use chart-based algorithms with explicit state management, requiring complex bookkeeping of partial parse states.

### Matrix-Based Approach
This implementation reformulates TAG parsing as:

1. **Grammar Preprocessing**: Convert elementary trees into sparse transition matrices
2. **State Representation**: Encode parser state as sparse vectors
3. **Token Processing**: Update state via matrix-vector multiplication
4. **Parse Extraction**: Reconstruct trees from final state matrices

**Key Advantage**: Leverages decades of optimization in sparse linear algebra libraries, with potential for GPU acceleration.

## Testing & Validation

### Comprehensive Random Testing

The parser has been validated with **22+ million randomly generated test cases**:

```bash
# Run random grammar generation tests
pytest tests/test_random_grammar_generation.py -v

# See detailed testing methodology
cat RANDOM_GRAMMAR_TESTING.md
```

This extensive testing framework:
- Generates random grammars with varying complexity
- Creates valid test strings for each grammar
- Validates parsing correctness across millions of cases
- Ensures numerical stability and edge case handling

### Dataset Benchmarks

```bash
# Run dataset-based tests
pytest tests/test_dataset_based_parsing.py

# See benchmark documentation
cat benchmarks/DATASET_UNIT_TESTS.md
```

Tested against standard NLP datasets including XTAG English Grammar and Penn Treebank-derived test cases.

## Documentation

- **[Algorithm Explanation](docs/algorithm_explanation.md)**: Detailed description of the sparse matrix approach
- **[Mathematical Foundation](docs/mathematical_foundation.md)**: Theoretical basis and complexity analysis
- **[Random Testing Methodology](RANDOM_GRAMMAR_TESTING.md)**: How 22M+ test cases validate correctness
- **[Dataset Testing](benchmarks/DATASET_UNIT_TESTS.md)**: Comprehensive dataset testing documentation
- **[API Reference](docs/api_reference.md)**: Complete API documentation

## Research & Citation

This is the implementation of the patented method described in US Patent US20190286695A1.

### Patent

**US Patent US20190286695A1**: "Left-to-Right Parser for Tree-adjoining Grammar"
- Inventor: Nen Van Huynh
- Patent Link: [US20190286695A1](https://patents.google.com/patent/US20190286695A1)
- This software implements the patented matrix-vector representation method for efficient left-to-right TAG parsing

### Academic Citation

If you use this work in your research, please cite:

```bibtex
@patent{huynh2019tag,
  title={Left-to-Right Parser for Tree-adjoining Grammar},
  author={Huynh, Nen Van},
  number={US20190286695A1},
  year={2019},
  url={https://patents.google.com/patent/US20190286695A1}
}

@article{huynh2024tag,
  title={Generalized Left-to-Right Parser for Tree-Adjoining Grammars Using Sparse Matrices},
  author={Huynh, Nen and Chang, Jen-Mei},
  journal={arXiv preprint},
  year={2024}
}
```

## Technical Highlights

- Novel algorithmic approach to a classical NLP problem
- Sound theoretical foundation with complexity analysis
- Clean architecture with type safety and comprehensive testing
- Performance optimization through sparse matrix operations
- Extensive validation methodology with millions of test cases

## Dependencies

- Python 3.10+
- NumPy ≥ 1.20.0 (numerical computing)
- SciPy ≥ 1.7.0 (sparse matrix operations)
- pytest ≥ 7.0.0 (testing)

## License

MIT License - see [LICENSE](LICENSE) for details.

## Contact

**Nen Huynh**
📧 nvhuynh16@gmail.com
🔗 [GitHub Repository](https://github.com/NenH/tag-parser)

---

*This project demonstrates advanced computational linguistics research implemented with production-quality software engineering practices.*