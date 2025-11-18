def solve_problem(tasks):
    done = []                # tasks we finished
    all_tasks = []           # list of every task name

    # collect all task names and dependency names
    for t in tasks:
        if t["task"] not in all_tasks:
            all_tasks.append(t["task"])
        if t["depends_on"] not in all_tasks:
            all_tasks.append(t["depends_on"])

    while True:
        added = False

        # complete tasks whose dependency is done
        for t in tasks:
            need = t["depends_on"]
            task = t["task"]

            if need in done and task not in done:
                done.append(task)
                added = True

        # add root tasks (tasks that no one depends on)
        only_tasks = [x["task"] for x in tasks]
        for t in tasks:
            dep = t["depends_on"]
            if dep not in only_tasks:     # means no one depends on this dependency
                if dep not in done:
                    done.insert(0, dep)   # put root at beginning
                    added = True

        if not added:
            break

    # check for any missing task → cycle case
    for t in all_tasks:
        if t not in done:
            raise ValueError("Cycle found!")

    return done


# -------------------------
# Testing the function
# -------------------------
tasks = [
    {"task": "B", "depends_on": "A"},
    {"task": "C", "depends_on": "B"},
    {"task": "D", "depends_on": "B"},
    {"task": "E", "depends_on": "C"},
]

print(solve_problem(tasks))
