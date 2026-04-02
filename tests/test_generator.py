"""Tests for the HTML report generator."""

from __future__ import annotations

import os
import tempfile

import pytest

from src.parser.xml_parser import parse_export
from src.reports.generator import generate_report

FIXTURE_XML = os.path.join(
    os.path.dirname(__file__), "fixtures", "sample_export.xml"
)


@pytest.fixture(scope="module")
def parsed_data_dir():
    """Parse the fixture XML into a temporary directory (once per module)."""
    with tempfile.TemporaryDirectory() as tmpdir:
        data_dir = os.path.join(tmpdir, "data")
        parse_export(FIXTURE_XML, data_dir)
        yield data_dir


@pytest.fixture(scope="module")
def report_html(parsed_data_dir):
    """Generate a full report and return its HTML content."""
    with tempfile.TemporaryDirectory() as tmpdir:
        out_path = os.path.join(tmpdir, "report.html")
        generate_report(
            data_dir=parsed_data_dir,
            output_path=out_path,
        )
        with open(out_path, encoding="utf-8") as fh:
            yield fh.read()


# ── Test: report file is created at the specified output path ──────────────

def test_creates_html_file(parsed_data_dir):
    with tempfile.TemporaryDirectory() as tmpdir:
        out_path = os.path.join(tmpdir, "sub", "report.html")
        result_path = generate_report(
            data_dir=parsed_data_dir,
            output_path=out_path,
        )
        assert os.path.isfile(result_path)
        assert os.path.isfile(out_path)


# ── Test: HTML contains all four required sections ─────────────────────────

def test_html_contains_executive_summary(report_html):
    assert "Executive Summary" in report_html


def test_html_contains_trends(report_html):
    assert "Trends" in report_html


def test_html_contains_correlations(report_html):
    assert "Correlations" in report_html


def test_html_contains_anomalies(report_html):
    assert "Anomalies" in report_html


# ── Test: Plotly JS is loaded ──────────────────────────────────────────────

def test_html_contains_plotly(report_html):
    assert "plotly" in report_html.lower()


# ── Test: metric filter works ─────────────────────────────────────────────

def test_metric_filter(parsed_data_dir):
    with tempfile.TemporaryDirectory() as tmpdir:
        out_path = os.path.join(tmpdir, "filtered.html")
        generate_report(
            data_dir=parsed_data_dir,
            output_path=out_path,
            metrics=["heart_rate"],
        )
        with open(out_path, encoding="utf-8") as fh:
            html = fh.read()
        assert "Heart Rate" in html
