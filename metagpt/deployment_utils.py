import sys
import os
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
from pathlib import Path
import yaml
import argparse
from metagpt.const import set_workspace_root, get_workspace_root
import time
import random
import asyncio
# TODO: delete after verifying moving instrumentation to app works.
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import (
OTLPSpanExporter)
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import (BatchSpanProcessor,
                                            ConsoleSpanExporter)
from opentelemetry.trace import SpanKind, set_tracer_provider
from opentelemetry.trace.propagation.tracecontext import TraceContextTextMapPropagator
from opentelemetry.instrumentation.requests import RequestsInstrumentor
from opentelemetry.instrumentation.httpx import HTTPXClientInstrumentor
from opentelemetry.instrumentation.threading import ThreadingInstrumentor
from opentelemetry.semconv.resource import ResourceAttributes
from opentelemetry.sdk.resources import Resource # newly added
from opentelemetry import context as otel_context
from opentelemetry.instrumentation.asyncio import AsyncioInstrumentor
from opentelemetry.instrumentation.openai import OpenAIInstrumentor
from opentelemetry import trace

def write_metagptx_config(model_type="openai",modify_workspace = False,modify_config = True):
    home_dir = Path.home()
    config_dir = home_dir / ".metagpt"
    config_path = config_dir / "config2.yaml"
    config_dir.mkdir(parents=True, exist_ok=True)
    if modify_config:

        config_data = {
            "llm": {
                "api_type": model_type,
                "model": os.environ.get("MODEL_NAME", "default-model"),
                "base_url": os.environ.get("OPENAI_BASE_URL", "http://localhost:8000/v1"),
                "api_key": os.environ.get("OPENAI_API_KEY", "no-key"),
            },
            "repair_llm_output": True
        }

        with open(config_path, "w", encoding="utf-8") as f:
            yaml.dump(config_data, f, sort_keys=False, allow_unicode=True)
    if modify_workspace:
        rand= generate_time_salt_string()
        set_workspace_root(rand)
        print(get_workspace_root())


    print(f"✅ Config written to: {config_path}")

def generate_time_salt_string() -> str:
    timestamp = int(time.time())
    rand_int = random.randint(1000, 9999)
    return f"{timestamp}_{rand_int}"


def set_up_otel():
    otlp_endpoint = os.environ.get("OTEL_EXPORTER_OTLP_ENDPOINT", "http://localhost:4317")
    version = os.environ.get("VERSION")
    # Strip quotes if present
    otlp_endpoint = otlp_endpoint.strip('\"')
    version = version.strip('\"')
    os.environ["OTEL_SERVICE_NAME"] = f"metagpt-{version}"
    os.environ["OTEL_EXPORTER_OTLP_ENDPOINT"] = otlp_endpoint
    # print(version)
    # print(otlp_endpoint)
    for key, value in os.environ.items():
        print(f" env var -- {key}: {value}")
    # global otel_initialized,tracer
    # async with otel_lock:
    #     if not otel_initialized:
    # SERVICE_NAME = ResourceAttributes.SERVICE_NAME
    # tracer = trace_provider.get_tracer(f"taubench-tracer")
    # trace_provider = TracerProvider(
    #     resource=Resource.create({SERVICE_NAME: f'metagpt-{version}'})
    # )
    # set_tracer_provider(trace_provider)
    trace_provider = TracerProvider()
    trace.set_tracer_provider(trace_provider)
    otlp_exporter = OTLPSpanExporter()
    trace_provider.add_span_processor(BatchSpanProcessor(otlp_exporter))

    # 3. --- Optional Console Logging ---
    # (Optional) Add a console exporter for local debugging
    # if os.environ.get("OTEL_DEBUG_LOGGING", "false").lower() == "true":
    #     trace_provider.add_span_processor(BatchSpanProcessor(ConsoleSpanExporter()))


    trace_provider.add_span_processor(
        BatchSpanProcessor(OTLPSpanExporter())
        # BatchSpanProcessor(
        #     OTLPSpanExporter(endpoint= otlp_endpoint, insecure=True)
        # )
    )
    # trace_provider.add_span_processor(BatchSpanProcessor(ConsoleSpanExporter()))
    tracer = trace_provider.get_tracer(f"Metagpt-tracer_{version}")
# trace_provider.add_span_processor(BatchSpanProcessor(ConsoleSpanExporter()))
    ThreadingInstrumentor().instrument()
    RequestsInstrumentor().instrument()
    HTTPXClientInstrumentor().instrument()
    OpenAIInstrumentor().instrument()
    AsyncioInstrumentor().instrument()
    otel_initialized = True
    return tracer

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="argument for running the whole task")
    parser.add_argument("--task", type=str, default="write a 2048 game", help="the task you are using")
    # parser.add_argument("--no-modify_workspace", dest="modify_workspace", action="store_false")
    # parser.set_defaults(modify_workspace=True)
    # parser.add_argument("--no-modify_config", dest ="modify_config", action="store_false")
    # parser.set_defaults(modify_workspace=True)
    # parser.set_defaults(modify_config=True)
    args = parser.parse_args()
    r=random.randint(0,10000)
    tracer = set_up_otel()
    # write_metagptx_config(args.model_type)
    from metagpt.software_company import alternative_start_up

    with tracer.start_as_current_span(f"metagpt_main_task_{args.task[:25]}_{r}", kind=SpanKind.SERVER):
        asyncio.run(alternative_start_up(args.task, n_round = 30))