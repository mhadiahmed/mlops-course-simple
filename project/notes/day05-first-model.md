Day 5 — First real model

Today I trained my first real model, logistic regression. It learns a weight for each feature, adds them into a score, turns the score into a probability, and predicts churn when the probability is 0.5 or more.

Results:

Dummy baseline: 75% accuracy, flagged 0 customers.
5-column model: 76.7% accuracy, flagged 95 customers.
3-column model: 77% accuracy, flagged 72 customers.
The real models beat the dummy, but accuracy only moved a little. The dummy flagged nobody, so it is useless even at 75%. The real models flagged customers, so they are doing something useful. This is the accuracy trap from Day 4.

Interesting result: my 3-column model got higher accuracy than the 5-column model, and flagged fewer customers. I think this is because the three columns — tenure, support tickets, and late payments — are closer to churn, so they give a more direct answer. The other two columns are weaker and can add noise. But the difference is small, only 3 customers out of 1,000, so I should not conclude too much. The lesson is: more features do not always mean a better model.

We did not use contract_type today because it is text, and the model needs numbers. We will turn it into numbers on Day 6.