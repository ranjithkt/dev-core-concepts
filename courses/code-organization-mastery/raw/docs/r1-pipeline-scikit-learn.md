---
concept: Pipeline
source: scikit-learn — Pipelines and composite estimators
url: https://scikit-learn.org/stable/modules/compose.html
hub_or_docs: docs
captured_at: 2026-07-17T16:35:00-04:00
captured_by: research-r1
---

Extract (relevant sections):

"Pipeline can be used to chain multiple estimators into one. This is useful as there is
often a fixed sequence of steps in processing the data, for example feature selection,
normalization and classification."

"The most common tool used for composing estimators is a Pipeline. Pipelines require all
steps except the last to be a transformer. ... A pipeline exposes all methods provided by
the last estimator: if the last step provides a transform method, then the pipeline would
have a transform method and behave like a transformer."

"The Pipeline is built using a list of (key, value) pairs, where the key is a string
containing the name you want to give this step and value is an estimator object."

From the API page (sklearn.pipeline.Pipeline): "A sequence of data transformers with an
optional final predictor. Pipeline allows you to sequentially apply a list of transformers
to preprocess the data and, if desired, conclude the sequence with a final predictor ...
Intermediate steps of the pipeline must be transformers, that is, they must implement fit
and transform methods. The final estimator only needs to implement fit."

Evidence for "Pipeline": a named container that composes an *ordered sequence of stages*
(each doing one transform) into a single callable unit — the canonical data-processing
pipeline. Note the shorthand make_pipeline() constructor and step caching via `memory`.
