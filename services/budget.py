
def calculate_budget(budget, transport, stay, food, activities, local_transport):
    expenses = {
        "Transport": transport,
        "Stay": stay,
        "Food": food,
        "Activities": activities,
        "Local Transport": local_transport
    }

    total = sum(expenses.values())
    remaining = budget - total

    return {
        "budget": budget,
        "expenses": expenses,
        "total": total,
        "remaining": remaining,
        "within_budget": total <= budget
    }
