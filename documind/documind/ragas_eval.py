"""Optional LLM-judged retrieval metrics. Needs OPENAI_API_KEY (paid).
Usage: python -m documind.ragas_eval "hash|sentence_512|hybrid|none"
"""
import json
import sys
from langchain_openai import ChatOpenAI
from ragas import EvaluationDataset, evaluate
from ragas.llms import LangchainLLMWrapper
from ragas.metrics import LLMContextPrecisionWithReference, LLMContextRecall

traces = json.load(open("results/traces.json"))[sys.argv[1]]
data = EvaluationDataset.from_list([
    {"user_input": t["question"], "retrieved_contexts": t["contexts"], "reference": t["answer"]}
    for t in traces])
llm = LangchainLLMWrapper(ChatOpenAI(model="gpt-4o-mini", temperature=0))
print(evaluate(data, metrics=[LLMContextRecall(), LLMContextPrecisionWithReference()], llm=llm))
