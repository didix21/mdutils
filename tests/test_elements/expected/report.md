# Nightly test report

Build `a65cb8b` on *master* · [CI run](https://ci.example/1)

- [Summary](#summary)
- [Failures](#failures)
  - [unit](#unit)

## Summary

Overall result: **❌ 2 failed**.

Plain strings are **Markdown**, so you can write it directly.

| Suite | Passed | Failed | Status |
| :--- | ---: | ---: | :---: |
| unit | 120 | 2 | **❌ 2 failed** |
| integration | 32 | 0 | **✅ pass** |

> [!WARNING]
> 2 tests failed.

## Failures

### unit

**Test:** test\_\*\_slow

<details>
<summary>Log</summary>

```text
  File 'a.py'
AssertionError
```

</details>

**Test:** test_a\|b

<details>
<summary>Log</summary>

````text
```
x
```
````

</details>

## Appendix

```bash
pip install mdutils
```
