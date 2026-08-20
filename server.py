import asyncio
from concurrent.futures import ThreadPoolExecutor
import uvicorn
from starlette.applications import Starlette
from starlette.responses import JSONResponse, HTMLResponse
from starlette.routing import Route

# Import combined source integration
import sources

executor = ThreadPoolExecutor(max_workers=4)

async def homepage(request):
    """Serve the single page application HTML."""
    try:
        with open("index.html", "r", encoding="utf-8") as f:
            html_content = f.read()
        return HTMLResponse(html_content)
    except FileNotFoundError:
        return HTMLResponse("<h1>index.html not found</h1>", status_code=404)

async def api_query(request):
    """
    Search endpoint.
    Queries Wikipedia summary and Britannica search results in parallel.
    """
    q = request.query_params.get("q", "").strip()
    if not q:
        return JSONResponse({"error": "Query parameter 'q' is required"}, status_code=400)
    
    loop = asyncio.get_running_loop()
    
    # Run the blocking network requests in a thread pool to keep the event loop responsive
    wiki_task = loop.run_in_executor(executor, sources.get_wikipedia_summary, q)
    brit_task = loop.run_in_executor(executor, sources.search_britannica, q)
    
    wiki_res, brit_res = await asyncio.gather(wiki_task, brit_task)
    
    return JSONResponse({
        "wikipedia": wiki_res,
        "britannica": brit_res
    })

async def api_britannica_article(request):
    """
    Fetch full article details for a given Britannica article URL.
    """
    url = request.query_params.get("url", "").strip()
    if not url:
        return JSONResponse({"error": "Query parameter 'url' is required"}, status_code=400)
    
    loop = asyncio.get_running_loop()
    article = await loop.run_in_executor(executor, sources.get_britannica_article, url)
    return JSONResponse(article)

routes = [
    Route("/", homepage),
    Route("/api/query", api_query),
    Route("/api/britannica", api_britannica_article),
]

app = Starlette(debug=True, routes=routes)

if __name__ == "__main__":
    print("Starting server on http://127.0.0.1:8000 ...")
    uvicorn.run("server:app", host="127.0.0.1", port=8000, reload=True)
