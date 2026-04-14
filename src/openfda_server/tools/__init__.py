"""Tool registration package for openFDA datasets."""

from fastmcp import FastMCP

from .device_510k import register_device_510k_tools


def register_tools(mcp: FastMCP) -> None:
    """Register dataset-specific tools with the MCP server."""
    register_device_510k_tools(mcp)
