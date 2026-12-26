# Day 9 — Random Forest

## What is a decision tree?
A decision tree is a model that asks yes/no questions in a tree style.
Example — I want to buy a laptop:
- Is your dad rich?
  - Yes: buy a Mac
  - No: do you have a life?
    - Yes: buy Windows
    - No: do you care about security?
      - Yes: Linux
      - No: buy a Chrome device

The model learns the questions from the training data. I do not write them.

## How does a random forest make a prediction?
A random forest is a bunch of trees. Each tree learns from a slightly
different part of the data. For a new customer, all the trees vote,
and the majority answer wins. The share of trees voting churn is
about the churn probability.

## Which model is best on validation?
Logistic regression. Validation ROC-AUC 0.773, against 0.734 for the
unlimited forest and 0.757 for the depth-6 forest.

## Unlimited forest train accuracy 1.000 — good news?
No. This is overfitting. The trees memorized the training customers,
so train is 1.000 but validation is only 0.767. A big gap means the
model will be weaker on new customers.

## What did max_depth=6 change?
max_depth limits how many questions a tree can ask.
Good change: train accuracy fell to 0.793, close to validation 0.774.
The trees memorize much less.
Bad change: recall fell to 0.172. The model catches far fewer real
churners. Simpler trees learn less.

## Which model would I choose today?
Logistic regression. It has the best validation ROC-AUC, it is not
overfitting or underfitting, and its score is honest and close to
what I need so far. A more complex model is not always a better model.