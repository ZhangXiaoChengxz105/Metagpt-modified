from quart import Quart, request, jsonify
import os
import logging
# import asyncio
from metagpt.deployment_utils import write_metagptx_config
from metagpt.software_company import alternative_start_up
from metagpt.const import get_workspace_root
# import shutil
import subprocess
import asyncio
import json

# from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import (
# OTLPSpanExporter)
# from opentelemetry.sdk.trace import TracerProvider
# from opentelemetry.sdk.trace.export import (BatchSpanProcessor,
#                                         ConsoleSpanExporter)
# from opentelemetry.trace import SpanKind, set_tracer_provider
# from opentelemetry.trace.propagation.tracecontext import TraceContextTextMapPropagator
# from opentelemetry.instrumentation.requests import RequestsInstrumentor
# from opentelemetry.instrumentation.httpx import HTTPXClientInstrumentor
# from opentelemetry.instrumentation.threading import ThreadingInstrumentor
# from opentelemetry.instrumentation.openai import OpenAIInstrumentor
# # tracer = trace_provider.get_tracer(f"taubench-tracer")
# trace_provider = TracerProvider()
# set_tracer_provider(trace_provider)

# trace_provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter()))
# # trace_provider.add_span_processor(BatchSpanProcessor(ConsoleSpanExporter()))
# tracer = trace_provider.get_tracer(f"openevolve-tracer")

# ThreadingInstrumentor().instrument()
# RequestsInstrumentor().instrument()
# HTTPXClientInstrumentor().instrument()
# OpenAIInstrumentor().instrument()

app = Quart(__name__)
app.config["api_type"] = "openai"
@app.route('/execute', methods=['POST'])
async def app_run():
    #TODO: temporary implementation for task loading. improve later
    base_dir = os.path.dirname(os.path.abspath(__file__))
    script_path = os.path.join(base_dir, "metagpt", "deployment_utils.py")
    data_path = os.path.join(base_dir,"mbpp.json")
    tasks = {}
    with open(data_path, 'r', encoding='utf-8') as file:
        tasks["mbpp"] = json.load(file)
    with open(os.path.join(base_dir, "humaneval-py.jsonl"), 'r') as file:
        tasks["humaneval"] = [json.loads(line) for line in file.readlines()]
    with open(os.path.join(base_dir, "custom.json"), 'r') as file:
        tasks["custom"] = json.load(file)
    try:
        # with tracer.start_as_current_span("app_run", kind=SpanKind.SERVER):
        logging.info("Received request")
        args = await request.get_json()
        dataset = args.get("dataset", None)
        task_id = args.get("task_id")
        task_id = int(task_id)
        if dataset is None or task_id > len(tasks[dataset])-1:
            return jsonify({"status": "error", "message": "Invalid 'dataset' or 'task_id' parameter"}), 400

        if dataset in ["mbpp", "custom"]:
            task= tasks[dataset][task_id]
        elif dataset == "humaneval":
            task= tasks[dataset][task_id]["prompt"]

        if not task:
            return jsonify({"status": "error", "message": "Missing 'task' parameter"}), 400

        command = ["python",script_path,'--task',task]
        env = os.environ.copy()
        env["OTEL_EXPORTER_OTLP_ENDPOINT"] = os.environ.get("OTEL_EXPORTER_OTLP_ENDPOINT", "")
        env["VERSION"] = os.environ.get("VERSION", "")

        api_type = app.config.get("api_type", "openai")
        write_metagptx_config(api_type, modify_workspace=False,modify_config= False)
        process = await asyncio.create_subprocess_exec(
            *command,
            stdout=None,
            # stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            env=env
        )

        # 2. Wait for the process and get its output
        stdout, stderr = await process.communicate()

        # 3. Check the return code to see if the script succeeded
        if process.returncode == 0:
            return jsonify({"status": "success", "message": "Task executed successfully"}), 200
        else:
            # Log the error and return an error response
            error_message = stderr.decode()
            logging.error(f"Subprocess failed with return code {process.returncode}:\n{error_message}")
            return jsonify({"status": "error", "message": f"Task failed: {error_message}"}), 500

    except Exception as e:
        logging.exception("Error in app_run")
        return jsonify({"status": "error", "message": str(e)}), 500



@app.before_serving
async def startup():
    api_type = app.config.get("api_type")
    write_metagptx_config(api_type,False,True)