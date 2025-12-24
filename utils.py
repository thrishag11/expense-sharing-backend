def equal_split(total, users):
    share = total / len(users)
    return {user: share for user in users}

def exact_split(splits):
    return splits

def percent_split(total, splits):
    return {
        user: (total * percent / 100)
        for user, percent in splits.items()
    }
