# datadog-python-profiling-with-otel-manual-traces

Demonstrates the ability to use Datadog SDK Profiling (manually) and OpenTelemetry SDK Traces (manual) in the same Python app.

## Execution

```bash
OTEL_EXPORTER_OTLP_ENDPOINT=<otel-hostname>:4317 \
DD_TRACE_AGENT_URL=http://<ddagent-hostname>:8126 \
    uv run main.py
```

where:

- `otel-hostname` is the name of the host running the OpenTelemetry collector
- `ddagent-hostname` is the name of the host running the Datadog Agent

> NOTE: If the Datadog Agent is _not_ running on the same host as the Python app, be sure to enable `apm_non_local_traffic` in the Datadog Agent as in this example:
> 
> ```yaml
> apm_config:
>   ## @param enabled - boolean - optional - default: true
>   ## @env DD_APM_ENABLED - boolean - optional - default: true
>   ## Set to true to enable the APM Agent.
>   enabled: true
> 
>   ## @param apm_non_local_traffic - boolean - optional - default: false
>   ## @env DD_APM_NON_LOCAL_TRAFFIC - boolean - optional - default: false
>   ## Set to true so the Trace Agent listens for non local traffic,
>   ## i.e if Traces are being sent to this Agent from another host/container
>   apm_non_local_traffic: true
> 
>   ## @param receiver_port - integer - optional - default: 8126
>   ## @env DD_APM_RECEIVER_PORT - integer - optional - default: 8126
>   ## The port that the trace receiver should listen on.
>   ## Set to 0 to disable the HTTP receiver.
>   receiver_port: 8126
> ```
> This will enable the Datadog Agent to listen on all network interfaces and not just **localhost**.

## Testing

Point a web browser to http://localhost:8000 or curl http://localhost:8000/ for a basic HTTP GET. The trace should be visible in Datadog.

## Profiling

Profiling is enabled by default. To disable profiling, set the environment variable `DD_PROFILING_ENABLED` to `false`.

To create some activity, curl http://localhost:8000/compute and look for the profiling to show up in Datadog.