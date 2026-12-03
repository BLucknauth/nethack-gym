# Optional fmri-gym integration tests

These tests require a matching fmri-gym checkout and its recording dependencies.
They are retained here for migration and are not part of the standalone test suite.
Run them explicitly in that integration environment:

```sh
python -m pytest integration_tests
```

The fmri-gym repository should own these tests once the extraction is integrated.
