install.packages("rpart")
install.packages("rpart.plot")

library(rpart)
library(rpart.plot)

# Dataset
data <- data.frame(
  hours = c(1, 2, 3, 4, 5, 6),
  result = factor(c(
    "Fail", "Fail", "Fail",
    "Pass", "Pass", "Pass"
  ))
)

# Build decision tree
model <- rpart(
  result ~ hours,
  data = data,
  method = "class"
)

# Display tree
rpart.plot(model)

# Prediction
new_data <- data.frame(hours = 5)

prob <- predict(model, new_data, type = "class")
print(prob)