# Group 1 marks
group1 <- c(60, 65, 70, 75, 80)

# Group 2 marks
group2 <- c(70, 75, 80, 85, 90)

# Apply independent T-Test
result <- t.test(group1, group2)

print(result)
