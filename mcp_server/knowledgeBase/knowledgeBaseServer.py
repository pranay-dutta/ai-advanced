import logging

from fastmcp import FastMCP
from rag import search

mcp = FastMCP("Knowledge Base Server")
logger = logging.getLogger(__name__)

@mcp.tool
def search_knowledge_base(query: str):
    """Searches the Zorvex Technologies company knowledge base: leave, medical, HR, hiring, tech, incident reports and travel expense policies. Use it for any question about company policies or documents. Returns the most relevant passages with their source."""
    results = search(query, top_k=2)

    logger.info(f" Knowledge Base search: {query}" )
    for r in results:
        logger.info(f"  {r['score']:.2f} - {r['source']}  #{r['chunk_id']}")

    blocks = []
    for r in results:
        source_file_name = r["source"]
        chunk_id = r["chunk_id"]
        text = r["text"]

        header = f"[{source_file_name} #{chunk_id}]"
        block = f"{header}\n{text}"
        blocks.append(block)

    return "\n\n".join(blocks)

mcp.run(show_banner=False)