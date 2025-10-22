import json
import asyncio
import random
from fastapi import FastAPI
from fastapi.responses import HTMLResponse, StreamingResponse

app = FastAPI()


async def generate_json_data():
    try:
        for i in range(100):
            data = {"progress": i + 1}
            await asyncio.sleep(random.randint(1, 10) * 0.01)
            yield f"event:message\ndata:{json.dumps(data)}\n\n"

    except Exception as e:
        print(f"Client disconnected: {e}. Stopping stream and cleaning up.")
    finally:
        print("Streaming function finished or stopped.")


@app.get("/")
async def root():
    return HTMLResponse("""
    <html>
        <head>
            <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap@4.0.0/dist/css/bootstrap.min.css" integrity="sha384-Gn5384xqQ1aoWXA+058RXPxPg6fy4IWvTNh0E263XmFcJlSAwiGgFAW/dAiS6JXm" crossorigin="anonymous">
        </head>
        <body>
            <span style="font-size: 4rem" id="n">0</span>
            <div class="progress">
                <div id="progress-bar" class="progress-bar" role="progressbar" aria-valuenow="0" aria-valuemin="0" aria-valuemax="100"></div>
            </div>
        </body>
        <script>
            const n = document.getElementById("n");
            const p = document.getElementById("progress-bar");
            const eventSource = new EventSource("http://localhost:8000/stream-json");

            eventSource.addEventListener("message", (e) => {
                n.innerHTML = JSON.parse(e.data).progress + "%";
                p.setAttribute("style", "width: " + JSON.parse(e.data).progress + "%");
                p.setAttribute("aria-valuenow", JSON.parse(e.data).progress);
                if (n.innerHTML == "100%") {
                    eventSource.close();
                }
            });
        </script>
    </html>
    """)


@app.get("/stream-json", response_class=StreamingResponse)
async def stream_json_example():
    return StreamingResponse(
        content=generate_json_data(), media_type="text/event-stream"
    )
