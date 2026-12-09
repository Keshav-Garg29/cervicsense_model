# Cervisense

Cervisense is a feasibility project for flagging regions in cervical images that may contain a target lesion.

## Language

**Target lesion**  
A region containing invasive cervical carcinoma.

**Eligible pixel**

An annotated, non-outlier pixel in a **target lesion** or in reference-normal tissue that can contribute to training or evaluation.

**Patient reference label**

The verified invasive or healthy classification used in the primary patient benchmark.

**Flagged region**  
A region highlighted by the model as potentially containing a **target lesion**.

**Box precision**  
The share of evaluable predicted boxes that match a reference **target lesion** under the benchmark matching rule.

**Box probability**  
An estimate of how likely an individual **flagged region** is to contain a **target lesion**.
