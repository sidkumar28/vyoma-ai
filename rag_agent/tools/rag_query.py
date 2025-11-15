"""
Tool for querying Vertex AI RAG corpora and retrieving relevant information.
"""

import logging
import time
from google.adk.tools.tool_context import ToolContext
from google.api_core import exceptions
from google.api_core import retry as retry_lib
from vertexai import rag

from rag_agent.config import (
    DEFAULT_TOP_K,
    DEFAULT_DISTANCE_THRESHOLD,
    DEFAULT_CORPUS_NAME,
    DEFAULT_RANKER_MODEL
)

from rag_agent.tools.utils import check_corpus_exists, get_corpus_resource_name

# Configure retry with exponential backoff
rag_retry = retry_lib.Retry(
    initial=1.0,
    maximum=60.0,
    multiplier=2.0,
    deadline=300.0,  # 5 minutes total
    predicate=retry_lib.if_exception_type(
        exceptions.ResourceExhausted,
        exceptions.InternalServerError,
        exceptions.ServiceUnavailable,
        exceptions.DeadlineExceeded,
    ),
)

def rag_query(
    query: str,
    tool_context: ToolContext,
    corpus_name: str = "",
) -> dict:
    """
    Query a Vertex AI RAG corpus with a user question and return relevant information.

    Args:
        query (str): The text query to search for in the corpus
        tool_context (ToolContext): The tool context
        corpus_name (str): Optional corpus name. If empty, uses the default corpus.

    Returns:
        dict: The query results and status
    """
    try:
        # Use default corpus if none specified
        if not corpus_name:
            corpus_name = DEFAULT_CORPUS_NAME
            logging.info(f"No corpus specified, using default: {corpus_name}")
        
        # Check if the corpus exists
        if not check_corpus_exists(corpus_name, tool_context):
            return {
                "status": "error",
                "message": f"Corpus '{corpus_name}' does not exist.",
                "query": query,
                "corpus_name": corpus_name,
            }

        # Get the corpus resource name
        corpus_resource_name = get_corpus_resource_name(corpus_name)

        # Configure retrieval parameters without reranking (to avoid permission issues)
        rag_retrieval_config = rag.RagRetrievalConfig(
            top_k=min(DEFAULT_TOP_K, 10),
            filter=rag.Filter(vector_distance_threshold=DEFAULT_DISTANCE_THRESHOLD),
            # Ranking disabled due to permission requirements
            # ranking=rag.Ranking(
            #     rank_service=rag.RankService(model_name=DEFAULT_RANKER_MODEL)
            # ),
        )

        # Perform the query with retry logic
        logging.info(f"Performing retrieval query on corpus '{corpus_name}'")
        
        @rag_retry
        def _execute_query():
            return rag.retrieval_query(
                rag_resources=[
                    rag.RagResource(
                        rag_corpus=corpus_resource_name,
                    )
                ],
                text=query,
                rag_retrieval_config=rag_retrieval_config,
            )
        
        # Execute with automatic retry
        response = _execute_query()

        # Process the response into a more usable format
        results = []
        if hasattr(response, "contexts") and response.contexts:
            for ctx_group in response.contexts.contexts:
                result = {
                    "source_uri": getattr(ctx_group, "source_uri", ""),
                    "source_name": getattr(ctx_group, "source_display_name", ""),
                    "text": getattr(ctx_group, "text", ""),
                    "score": getattr(ctx_group, "score", 0.0),
                }
                results.append(result)

        # If we didn't find any results
        if not results:
            return {
                "status": "warning",
                "message": f"No results found for query: '{query}'",
                "query": query,
                "corpus_name": corpus_name,
                "results": [],
                "results_count": 0,
            }

        return {
            "status": "success",
            "message": f"Successfully queried corpus '{corpus_name}'",
            "query": query,
            "corpus_name": corpus_name,
            "results": results,
            "results_count": len(results),
        }

    except exceptions.ResourceExhausted as e:
        error_msg = f"Rate limit exceeded: {str(e)}"
        logging.error(error_msg)
        return {
            "status": "error",
            "message": "The system is currently overloaded. Please try again in a few moments.",
            "query": query,
            "corpus_name": corpus_name,
        }
    
    except exceptions.DeadlineExceeded as e:
        error_msg = f"Query timeout: {str(e)}"
        logging.error(error_msg)
        return {
            "status": "error",
            "message": "The query took too long. Please try a more specific question.",
            "query": query,
            "corpus_name": corpus_name,
        }
    
    except Exception as e:
        error_msg = f"Error querying corpus: {repr(e)}"
        logging.error(error_msg)
        return {
            "status": "error",
            "message": "Unable to search the legal database at this time. Please try again.",
            "query": query,
            "corpus_name": corpus_name,
        }
