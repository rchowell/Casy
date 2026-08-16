# Casy

A database on object storage using compare-and-swap (CAS).

## Commits

Each write follows the same pattern.

1. PutObject new data file
2. PutObject new manifest
3. CAS manifest pointer

## Layout

We use a simple layout which has the HEAD manifest pointer, the collection of
manifests, then the collection of data files.

```
HEAD
manifests/<uuid>.json
data/<uuid>.jsonl
```

## SDK

The SDK has three actions:

- insert
- scan

