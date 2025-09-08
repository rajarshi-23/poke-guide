# Pokemon Battle Guide

A comprehensive web application for Pokemon battle strategy and analysis, built with Neo4j graph database and Flask.

## Overview

This project demonstrates advanced graph database concepts by modeling Pokemon battle mechanics as interconnected relationships. It provides multiple interfaces for different user types, from casual trainers to power users.

## Features

- **Neo4j Graph Database**: Complex Pokemon relationships modeled as nodes and edges
- **Advanced Cypher Queries**: Type effectiveness calculations and dual-type interactions
- **Multiple Interfaces**: Terminal commands and intuitive web forms
- **Real-time Analysis**: Battle matchups, move sets, and strategic recommendations
- **Performance Optimization**: Result randomization, custom limits, efficient queries

## Architecture

### Database Schema
- **Pokemon** nodes with HAS_TYPE relationships to **Type** nodes
- **Move** nodes with IS_TYPE relationships and CAN_USE connections to Pokemon
- **EFFECTIVE_AGAINST** relationships with multiplier properties for type effectiveness

### Application Structure
```
├── app.py                 # Flask backend with all routes
├── pokemon_helpers.py     # Neo4j helper functions
├── templates/
│   ├── home.html         # Landing page
│   ├── terminal.html     # Command-line interface
│   ├── moves.html        # Move explorer
│   └── matchups.html     # Battle matchups
└── README.md
```

## Installation & Setup

### Prerequisites
- Python 3.7+
- Neo4j Database
- Pokemon dataset loaded into Neo4j

### Installation
```bash
# Clone the repository
git clone https://github.com/rajarshi-23/poke-guide.git
cd poke-guide

# Install dependencies
pip install flask neo4j

# Configure database connection in pokemon_helpers.py
uri = "bolt://localhost:7687"
username = "neo4j"
password = "your_password"

# Run the application
python app.py
```

Visit `http://localhost:5000` to access the application.

## Usage

### Web Interface
1. **Home Page**: Project overview and navigation
2. **Quick Terminal**: Command-line interface for power users
3. **Move Explorer**: Menu-driven move queries with type filtering
4. **Battle Matchups**: Comprehensive battle analysis (4 matchup types)

### Terminal Commands
```bash
# Pokemon moves (with optional type filter and limit)
\pikachu moves
\charizard fire moves 10

# Weakness analysis
\weak-to water pokemon 15
\weak-to blastoise type 5

# Strength analysis  
\strong-against fire pokemon 20
\strong-against venusaur type

# Move learners
\learns thunderbolt electric 12
\learns surf 25
```

## Key Features

### Graph Database Advantages
- **Complex Relationships**: Handles dual-type Pokemon and move interactions
- **Efficient Queries**: Optimized Cypher for type effectiveness calculations
- **Scalable Design**: Easy to add new Pokemon, types, and moves

### User Experience
- **Randomized Results**: Different Pokemon/moves each query for discovery
- **Custom Limits**: User-controlled result sizes (1-50)
- **Color-coded Types**: Visual type identification with distinct colors
- **Error Handling**: Graceful handling of invalid Pokemon/move names

### Performance Features
- **Result Limiting**: Prevents overwhelming users with too many results
- **Query Optimization**: Efficient database calls with proper indexing
- **Responsive Design**: Works across different screen sizes

## Technical Highlights

### Advanced Cypher Queries
- Type effectiveness multiplier calculations
- Dual-type Pokemon weakness/strength analysis
- Move learning relationships with type filtering
- Aggregation functions for complex battle scenarios

### Flask Architecture
- RESTful API endpoints for all functionality
- JSON responses for dynamic frontend updates
- Modular helper functions for database operations
- Error handling and input validation

## Neo4j Professional Skills Demonstrated

- **Graph Modeling**: Real-world domain (Pokemon) mapped to graph structure
- **Complex Traversals**: Multi-hop relationships for battle analysis
- **Performance Optimization**: Efficient queries with limits and filters
- **Relationship Properties**: Type effectiveness multipliers
- **Aggregation Functions**: Calculating combined type effectiveness
- **Data Import/Export**: Pokemon dataset integration

## Future Enhancements

- Pokemon stats integration (HP, Attack, Defense)
- Move power and accuracy data
- Battle simulation engine
- User accounts and team building
- Advanced analytics and recommendations

## Contributing

This project showcases Neo4j expertise for professional development. Contributions welcome for additional features or optimizations.

