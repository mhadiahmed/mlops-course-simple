Day 2 is about naming the parts of the data. The identifier is customer_id, and we do not use it for learning or prediction. The features are what the model learns from. The label is churned, what we want to predict.

I used drop to build X_numeric with 5 numeric feature columns, and selected churned as y. Both have 5,000 rows. contract_type is also a feature, but it is text, so we will convert it to numbers later.

A pattern from Day 1, like late payments, changes the probability of churn. It does not decide one customer's result.