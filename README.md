# compiler-config

OQC's task level compiler configuration. The compiler-config package is an internal dependency of [QAT](https://github.com/oqc-community/qat) 
(OQC's compiler and runtime) and a dependency of our QCaaS (Quantum Computing as a Service) client. *End users should not need to interact with this package except via QAT or QCAAS client.*

## Task settings

`TaskConfig` provides Pydantic v2 settings for the new compiler stack.
See the `compiler_config.task.TaskConfig` docstring for fields, defaults and schema version rules.
Legacy pipelines keep using `compiler_config.config.CompilerConfig`.

```python
from compiler_config import TaskConfig

settings = TaskConfig(shots=1000, post_selection=False, metadata={"name": "experiment"})
encoded = settings.model_dump_json()
restored = TaskConfig.model_validate_json(encoded)
```

#### Licence

This code in this repository is licensed under the BSD 3-Clause Licence.
Please see [LICENSE](LICENSE) for more information.