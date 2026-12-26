# Day 8: Data Leakage, Overfitting, and Underfitting

1. **Data leakage** means the model sees future information and predicts based on it. It is like a student who sees the exam answers before the exam. He already knows the answer, so his score looks perfect, but he did not really learn.

2. We remove `customer_id` from the features because it does not help the model make a decision. The model can memorize old customer IDs, but new customers have new IDs.

3. `cancellation_fee` is leakage because it shows the customer already left. That is the thing we are training the model to predict, so the business can talk to the customer before he leaves and try to solve his problem.

4. **Overfitting** means the model learns too much from the training data. Training score is high, but validation score is much lower.

5. **Underfitting** means the model learns too little. Training score is weak and validation score is also weak.

6. Another future feature would be `account_closed`, because the account closes only after the customer already left.