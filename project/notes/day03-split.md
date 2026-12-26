Day 3 is about splitting the data into three parts: 60% train, 20% validation, 20% test. The model learns from the train part only. Validation and test contain fresh customers the model never saw, so we can check if it learned a real pattern or only memorized.

Validation is used while choosing and improving the model. Test is used once at the end for the final score.

stratify keeps the churn rate almost the same in every part, about 25% here. random_state is the seed: the same seed gives the same split every run, so the result is reproducible