# compiler-config

OQC's task level compiler configuration. The compiler-config package is an internal dependency of [QAT](https://github.com/oqc-community/qat) 
(OQC's compiler and runtime) and a dependency of our QCaaS (Quantum Computing as a Service) client. *End users should not need to interact with this package except via QAT or QCAAS client.*

## Task settings

`TaskConfig` provides Pydantic v2 settings for OQC's experimental compiler stack.
It is not used by current production pipelines, which still use
`compiler_config.config.CompilerConfig`.
See the `compiler_config.task.TaskConfig` docstring for fields, defaults and schema version rules.

```python
from compiler_config.task import TaskConfig, parse_task_config_json

settings = TaskConfig(shots=1000, post_selection=False, metadata={"name": "experiment"})
encoded = settings.model_dump_json()
restored = parse_task_config_json(encoded)
```

`TaskConfig` and `TaskConfigV1_0` refer to the v1.0 model.
Use `parse_task_config_json` to select the model from `schema_version`.
Omitting the version selects v1.0. Unsupported versions are rejected.

#### Licence

This code in this repository is licensed under the BSD 3-Clause Licence.
Please see [LICENSE](LICENSE) for more information.