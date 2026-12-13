"""Gemeinsame Fixtures: die Mini-Instanz, an der jede Einheit von Hand geprüft wird (DEMO-PLAYBOOK §1b)."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


@pytest.fixture
def fuenfeck():
    """Das Fünfeck mit Gewicht 1: Handrechnung Max-Cut 4 (zwei benachbarte Knoten liegen immer auf derselben Seite), also 10 Grundzustände und 5 Bahnen."""
    return [(i, (i + 1) % 5, 1) for i in range(5)]
