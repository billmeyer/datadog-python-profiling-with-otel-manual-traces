from ddtrace.profiling import Profiler
from fastapi import FastAPI
import uvicorn
from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
import os
import time

service_name = "datadog-python-profiling-with-otel-manual-traces"
deploymentEnvironmentName = "dev"

prof = Profiler(
    service=service_name,  # if not specified, falls back to environment variable DD_SERVICE
    env=deploymentEnvironmentName,  # if not specified, falls back to environment variable DD_ENV
    version="1.0.3",   # if not specified, falls back to environment variable DD_VERSION
)
prof.start()  # Should be as early as possible, eg before other imports, to ensure everything is profiled

# Configure OpenTelemetry
resource = Resource(attributes={
    "service.name": service_name,
    "deployment.environment.name": deploymentEnvironmentName,
    "force_sample": "true",
})
provider = TracerProvider(resource=resource)

# The OTLP endpoint can be set via OTEL_EXPORTER_OTLP_ENDPOINT env var or provided here.
# Defaulting to localhost for demonstration.
otlp_exporter = OTLPSpanExporter(endpoint=os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT", "localhost:4317"), insecure=True)
processor = BatchSpanProcessor(otlp_exporter)
provider.add_span_processor(processor)
trace.set_tracer_provider(provider)

app = FastAPI()

@app.get("/")
async def root():
    return {"message": "Hello from datadog-python-profiling-with-otel-manual-traces!"}

@app.post("/data")
async def create_data(data: dict):
    return {"status": "created", "data": data}

@app.delete("/data")
async def delete_data():
    return {"status": "deleted"}

@app.get("/compute")
async def compute():
    # Heavy numerical computation: sum of squares for a large range
    # This is CPU-intensive and will take several seconds
    start_time = time.time()
    print(f"Starting computation at {start_time}")
    result = 0
    for i in range(50_000_000):
        result += i * i
    end_time = time.time()
    print(f"Ending computation at {end_time}")
    duration = end_time - start_time
    print(f"Computation took {duration:.2f} seconds")

    # Get the current span and add attributes
    current_span = trace.get_current_span()
    current_span.set_attribute("computation.result", str(result))
    current_span.set_attribute("computation.duration", duration)

    return {"status": "completed", "result": result, "duration": duration}

# Instrument FastAPI
FastAPIInstrumentor.instrument_app(app)

def main():
    print("Starting web server on http://127.0.0.1:8000")
    uvicorn.run(app, host="127.0.0.1", port=8000)

if __name__ == "__main__":
    main()
