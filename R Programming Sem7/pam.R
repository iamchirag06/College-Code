# Install package
install.packages("cluster")

# Load package
library(cluster)

# Create dataset
data <- data.frame(
  marks = c(2, 3, 4, 10, 11)
)

# Apply PAM clustering
result <- pam(data, k = 2)

# Display result
print(result)

# Display clusters
print(result$clustering)

# Display medoids
print(result$medoids)