#!/usr/bin/env python
# -*- coding: utf-8 -*-

import asyncio
from pathlib import Path

import typer
import time
import random
import shutil
from metagpt.const import CONFIG_ROOT,set_workspace_root,get_workspace_root
import os
from opentelemetry import trace
from metagpt.config2 import config
from metagpt.context import Context
from metagpt.roles import (
    Architect,
    DataAnalyst,
    Engineer2,
    ProductManager,
    TeamLeader,
    )
from metagpt.team import Team
tracer = trace.get_tracer("metagpt-tracer")
# TODO: delete after verifying moving instrumentation to app works.
# from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import (
# OTLPSpanExporter)
# from opentelemetry.sdk.trace import TracerProvider
# from opentelemetry.sdk.trace.export import (BatchSpanProcessor,
#                                             ConsoleSpanExporter)
# from opentelemetry.trace import SpanKind, set_tracer_provider
# from opentelemetry.trace.propagation.tracecontext import TraceContextTextMapPropagator
# from opentelemetry.instrumentation.requests import RequestsInstrumentor
# from opentelemetry.instrumentation.httpx import HTTPXClientInstrumentor
# from opentelemetry.instrumentation.threading import ThreadingInstrumentor
# # from opentelemetry.instrumentation.langchain import LangchainInstrumentor
# from opentelemetry.sdk.resources import Resource # newly added
# from opentelemetry.semconv.resource import ResourceAttributes
# from opentelemetry import context as otel_context
# from opentelemetry.instrumentation.asyncio import AsyncioInstrumentor
# from opentelemetry.instrumentation.openai import OpenAIInstrumentor


# otel_initialized = False
# otel_lock = asyncio.Lock()
# tracer = None
def generate_time_salt_string() -> str:
    timestamp = int(time.time())
    rand_int = random.randint(1000, 9999)
    return f"{timestamp}_{rand_int}"


app = typer.Typer(add_completion=False, pretty_exceptions_show_locals=False)
from opentelemetry import trace
tracer = trace.get_tracer("metagpt-tracer")

@tracer.start_as_current_span("generate_repo")
async def generate_repo(
        idea,
        investment=3.0,
        n_round=5,
        code_review=True,
        run_tests=False,
        implement=True,
        project_name="",
        inc=False,
        project_path="",
        reqa_file="",
        max_auto_summarize_code=0,
        recover_path=None,
    ):
        """Run the startup logic. Can be called from CLI or other Python scripts."""
        with tracer.start_as_current_span("repo.setup"):
            # with tracer.start_as_current_span("repo.imports"):
            #     from metagpt.config2 import config
            #     from metagpt.context import Context
            #     from metagpt.roles import (
            #         Architect,
            #         DataAnalyst,
            #         Engineer2,
            #         ProductManager,
            #         TeamLeader,
            #     )
            #     from metagpt.team import Team
            config.update_via_cli(project_path, project_name, inc, reqa_file, max_auto_summarize_code)
            ctx = Context(config=config)

            if not recover_path:
                company = Team(context=ctx)
                company.hire(
                    [
                        TeamLeader(),
                        ProductManager(),
                        Architect(),
                        Engineer2(),
                        # ProjectManager(),
                        DataAnalyst(),
                    ]
                )

                # if implement or code_review:
                #     company.hire([Engineer(n_borg=5, use_code_review=code_review)])
                #
                # if run_tests:
                #     company.hire([QaEngineer()])
                #     if n_round < 8:
                #         n_round = 8  # If `--run-tests` is enabled, at least 8 rounds are required to run all QA actions.
            else:
                stg_path = Path(recover_path)
                if not stg_path.exists() or not str(stg_path).endswith("team"):
                    raise FileNotFoundError(f"{recover_path} not exists or not endswith `team`")

                company = Team.deserialize(stg_path=stg_path, context=ctx)
                idea = company.idea

        with tracer.start_as_current_span("invest_and_run"):
            company.invest(investment)
            await company.run(n_round=n_round, idea=idea)


        return ctx.kwargs.get("project_path")


@app.command("", help="Start a new project.")
async def startup(
        idea: str = typer.Argument(None, help="Your innovative idea, such as 'Create a 2048 game.'"),
        investment: float = typer.Option(default=3.0, help="Dollar amount to invest in the AI company."),
        n_round: int = typer.Option(default=5, help="Number of rounds for the simulation."),
        code_review: bool = typer.Option(default=True, help="Whether to use code review."),
        run_tests: bool = typer.Option(default=False, help="Whether to enable QA for adding & running tests."),
        implement: bool = typer.Option(default=True, help="Enable or disable code implementation."),
        project_name: str = typer.Option(default="", help="Unique project name, such as 'game_2048'."),
        inc: bool = typer.Option(default=False, help="Incremental mode. Use it to coop with existing repo."),
        project_path: str = typer.Option(
            default="",
            help="Specify the directory path of the old version project to fulfill the incremental requirements.",
        ),
        reqa_file: str = typer.Option(
            default="", help="Specify the source file name for rewriting the quality assurance code."
        ),
        max_auto_summarize_code: int = typer.Option(
            default=0,
            help="The maximum number of times the 'SummarizeCode' action is automatically invoked, with -1 indicating "
            "unlimited. This parameter is used for debugging the workflow.",
        ),
        recover_path: str = typer.Option(default=None, help="recover the project from existing serialized storage"),
        init_config: bool = typer.Option(default=False, help="Initialize the configuration file for MetaGPT."),
    ):
        """Run a startup. Be a boss."""
        # SERVICE_NAME = ResourceAttributes.SERVICE_NAME
        # # tracer = trace_provider.get_tracer(f"taubench-tracer")
        # trace_provider = TracerProvider(
        #     resource=Resource.create({SERVICE_NAME: 'MetaGpt'})
        # )
        # set_tracer_provider(trace_provider)


        # trace_provider.add_span_processor(
        #     BatchSpanProcessor(
        #         OTLPSpanExporter(endpoint= 'http://sprc00.csl.illinois.edu:4317', insecure=True)
        #     )
        # )
        # # trace_provider.add_span_processor(BatchSpanProcessor(ConsoleSpanExporter()))
        # tracer = trace_provider.get_tracer(f"Metagpt-tracer")
        # # trace_provider.add_span_processor(BatchSpanProcessor(ConsoleSpanExporter()))
        # ThreadingInstrumentor().instrument()
        # RequestsInstrumentor().instrument()
        # HTTPXClientInstrumentor().instrument()
        # LangchainInstrumentor().instrument()
        # AsyncioInstrumentor().instrument()
        # otel_initialized = True
        # with tracer.start_as_current_span("start_process", kind=SpanKind.SERVER) as span:

        if init_config:
            copy_config_to()
            return

        if idea is None:
            typer.echo("Missing argument 'IDEA'. Run 'metagpt --help' for more information.")
            raise typer.Exit()
        rand = generate_time_salt_string()
        set_workspace_root(rand)
        workspace = get_workspace_root()
        return_id = generate_repo(
            idea,
            investment,
            n_round,
            code_review,
            run_tests,
            implement,
            project_name,
            inc,
            project_path,
            reqa_file,
            max_auto_summarize_code,
            recover_path,
        )
        if workspace.exists() and workspace.is_dir():
            shutil.rmtree(workspace)
        # logging.info(f"Deleted workspace directory: {path}")
        return




async    def alternative_start_up(
            idea: str,
            investment: float = 3.0,
            n_round: int = 5,
            code_review: bool = True,
            run_tests: bool = False,
            implement: bool = True,
            project_name: str = "",
            inc: bool = False,
            project_path: str = "",
            reqa_file: str = "",
            max_auto_summarize_code: int = 0,
            recover_path: str = None,
            init_config: bool = False,
        ):
        ## alternative version with function arugment parsing
        "Run a startup. Be a boss."""
        # TODO: delete after verifying moving instrumentation to app works.
        # otlp_endpoint = os.environ.get("OTEL_EXPORTER_OTLP_ENDPOINT", "http://sprc00.csl.illinois.edu:4317")
        # version = os.environ.get("VERSION")
        # SERVICE_NAME = ResourceAttributes.SERVICE_NAME
        # trace_provider = TracerProvider(
        #     resource=Resource.create({SERVICE_NAME: f'MetaGpt_{version}'})
        # )
        # set_tracer_provider(trace_provider)

        # trace_provider.add_span_processor(
        #     BatchSpanProcessor(
        #         OTLPSpanExporter(endpoint=otlp_endpoint, insecure=True)
        #     )
        # )
        # tracer = trace_provider.get_tracer(f"Metagpt-tracer")
        # ThreadingInstrumentor().instrument()
        # RequestsInstrumentor().instrument()
        # HTTPXClientInstrumentor().instrument()

        # with tracer.start_as_current_span("start_process", kind=SpanKind.SERVER) as span:
        with tracer.start_as_current_span(f"setup"):
            if init_config:
                copy_config_to()
                return

            if idea is None:
                print("Missing argument 'IDEA'.")
                return

            rand = generate_time_salt_string()
            set_workspace_root(rand)
            workspace = get_workspace_root()
        return_id = await generate_repo(
            idea,
            investment,
            n_round,
            code_review,
            run_tests,
            implement,
            project_name,
            inc,
            project_path,
            reqa_file,
            max_auto_summarize_code,
            recover_path,
        )
        if workspace.exists() and workspace.is_dir():
            shutil.rmtree(workspace)
        # logging.info(f"Deleted workspace directory: {path}")
        return return_id


DEFAULT_CONFIG = """# Full Example: https://github.com/geekan/MetaGPT/blob/main/config/config2.example.yaml
# Reflected Code: https://github.com/geekan/MetaGPT/blob/main/metagpt/config2.py
# Config Docs: https://docs.deepwisdom.ai/main/en/guide/get_started/configuration.html
llm:
  api_type: "openai"  # or azure / ollama / groq etc.
  model: "gpt-4-turbo"  # or gpt-3.5-turbo
  base_url: "https://api.openai.com/v1"  # or forward url / other llm url
  api_key: "YOUR_API_KEY"
"""


def copy_config_to():
    """Initialize the configuration file for MetaGPT."""
    target_path = CONFIG_ROOT / "config2.yaml"

    # 创建目标目录（如果不存在）
    target_path.parent.mkdir(parents=True, exist_ok=True)

    # 如果目标文件已经存在，则重命名为 .bak
    if target_path.exists():
        backup_path = target_path.with_suffix(".bak")
        target_path.rename(backup_path)
        print(f"Existing configuration file backed up at {backup_path}")

    # 复制文件
    target_path.write_text(DEFAULT_CONFIG, encoding="utf-8")
    print(f"Configuration file initialized at {target_path}")


if __name__ == "__main__":
    app()
