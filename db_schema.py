# Name : PONNAM SRI SAI
# Created on : 2025
# Time : 12:00 PM
# Purpose : Database schema visualization script for VEPASY

"""
This script generates a visual representation of the database schema.
Run this script to generate 'static/images/schema.png' showing all tables and relationships.

Usage:
    python db_schema.py
    
Requirements:
    - sqlalchemy_schemadisplay
    - sqlalchemy
    - pydot
"""

from sqlalchemy_schemadisplay import create_schema_graph
from sqlalchemy import MetaData, create_engine

# Database connection - update path as needed
DATABASE_URI = 'sqlite:///instance/database.sqlite3'

def generate_schema_image():
    """Generate and save database schema visualization."""
    # Create engine and metadata
    engine = create_engine(DATABASE_URI)
    metadata = MetaData()
    
    # Reflect existing database schema
    metadata.reflect(bind=engine)
    
    # Create schema graph
    graph = create_schema_graph(
        engine,
        metadata=metadata,
        show_datatypes=True,
        show_indexes=True,
        rankdir='LR',
        concentrate=False
    )
    
    # Save to file
    output_path = 'static/images/schema.png'
    graph.write_png(output_path)
    print(f"Schema visualization saved to: {output_path}")
    
    return output_path

if __name__ == '__main__':
    generate_schema_image()
