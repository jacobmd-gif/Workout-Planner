
from dataclasses import dataclass
from drafter import *


# OPTIONS

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday",
        "Friday", "Saturday", "Sunday"]

GOALS = ["Build Muscle", "Lose Weight",
         "Improve Endurance", "Stay Fit"]

MUSCLE_GROUPS = ["Arms", "Legs", "Chest",
                 "Back", "Abs", "Full Body"]

EXERCISES = [
    "Bicep Curls",
    "Squats",
    "Push-Ups",
    "Bench Press",
    "Pull-Ups",
    "Planks",
    "Lunges",
    "Jumping Jacks"
]


# DATA CLASSES

@dataclass
class Workout:
    name: str
    muscle_group: str
    duration: int
    day: str
    completed: bool = False


@dataclass
class State:
    user_name: str
    fitness_goal: str
    available_days: list[str]
    weekly_goal: int
    workouts: list[Workout]


# HOME PAGE

@route
def index(state: State) -> Page:

    completed = 0

    for workout in state.workouts:
        if workout.completed:
            completed += 1

    return Page(state, [
        Header("FITNESS PLANNER"),
        "Plan. Train. Improve.",

        Header("Welcome " + (
            state.user_name if state.user_name else "to Your Workout Planner"
        ) + "!"),

        "Organize your workouts and keep track of your fitness goals.",


        Header("YOUR DASHBOARD"),

        "Fitness Goal: " + (
            state.fitness_goal if state.fitness_goal
            else "Not selected"
        ),

        "Planned Workouts: " + str(len(state.workouts)),

        "Completed Workouts: " + str(completed),

        "Weekly Workout Goal: " + str(state.weekly_goal),


        Header("GET STARTED"),

        Button("Create Profile", "profile"),
        Button("Create Workout", "new_workout"),
        Button("View My Workouts", "view_workouts"),
        Button("View Progress", "progress")
    ])


# PROFILE PAGE

@route
def profile(state: State) -> Page:

    content = [
        Header("CREATE YOUR PROFILE"),

        "Enter your information below.",

        "Your Name:",
        TextBox("user_name", state.user_name),

        "Choose Your Fitness Goal:",
        SelectBox("fitness_goal", GOALS),

        "Choose Your Available Workout Days:",
        "Click the boxes next to the days you are available."
    ]

    for day in DAYS:
        content.append(
            RelatedCheckBox(
                "available_days",
                day,
                day in state.available_days
            )
        )

    content.extend([
        "Weekly Workout Goal (1-7):",
        TextBox("weekly_goal", str(state.weekly_goal)),

        Button("Save Profile", "save_profile"),
        Button("Home", "index")
    ])

    return Page(state, content)


@route
def save_profile(state: State, user_name: str,
                 fitness_goal: str, available_days: list[str],
                 weekly_goal: int) -> Page:

    if user_name.strip() == "":
        return Page(state, [
            Header("Name Required"),
            "Please enter your name.",
            Button("Try Again", "profile")
        ])

    if weekly_goal < 1 or weekly_goal > 7:
        return Page(state, [
            Header("Invalid Goal"),
            "Enter a weekly goal between 1 and 7.",
            Button("Try Again", "profile")
        ])

    if len(available_days) == 0:
        return Page(state, [
            Header("Select Workout Days"),
            "Please choose at least one available day.",
            Button("Try Again", "profile")
        ])

    state.user_name = user_name
    state.fitness_goal = fitness_goal
    state.available_days = available_days
    state.weekly_goal = weekly_goal

    return Page(state, [
        Header("PROFILE SAVED!"),
        "Your profile has been updated.",
        Button("Home", "index"),
        Button("Create Workout", "new_workout")
    ])


# CREATE WORKOUT PAGE

@route
def new_workout(state: State) -> Page:

    if len(state.available_days) == 0:
        days = DAYS
    else:
        days = state.available_days

    return Page(state, [
        Header("CREATE A WORKOUT"),

        "Enter the information for your new workout.",


        "Workout Name:",
        "Example: Bench Press, Running, Squats",
        TextBox("name"),

        "Choose a Muscle Group:",
        SelectBox("muscle_group", MUSCLE_GROUPS),

        "Workout Duration (minutes):",
        "Example: 30",
        TextBox("duration"),

        "Choose a Workout Day:",
        SelectBox("day", days),


        Header("EXERCISE IDEAS"),

        "Here are some exercises you can add:",

        *EXERCISES,


        Button("Add Workout", "add_workout"),
        Button("View Workouts", "view_workouts"),
        Button("Home", "index")
    ])


@route
def add_workout(state: State, name: str,
                muscle_group: str, duration: int,
                day: str) -> Page:

    if name.strip() == "":
        return Page(state, [
            Header("Workout Name Required"),
            "Please enter a workout name.",
            Button("Try Again", "new_workout")
        ])

    if duration <= 0:
        return Page(state, [
            Header("Invalid Duration"),
            "Enter a duration greater than zero.",
            Button("Try Again", "new_workout")
        ])

    workout = Workout(
        name,
        muscle_group,
        duration,
        day
    )


    state.workouts.append(workout)

    return Page(state, [
        Header("WORKOUT ADDED!"),
        name + " was added successfully.",
        Button("View Workouts", "view_workouts"),
        Button("Add Another Workout", "new_workout"),
        Button("Home", "index")
    ])


# VIEW WORKOUTS PAGE

@route
def view_workouts(state: State) -> Page:

    content = [
        Header("MY WORKOUTS"),
        "View and manage your workout schedule.",
    ]

    if len(state.workouts) == 0:
        content.append("You have no workouts yet!")

    else:
        for index, workout in enumerate(state.workouts):

            content.append(Header(workout.name))

            content.append(
                "Muscle Group: " + workout.muscle_group
            )

            content.append(
                "Duration: " + str(workout.duration) + " minutes"
            )

            content.append(
                "Workout Day: " + workout.day
            )

            if workout.completed:
                content.append("Status: COMPLETED")
            else:
                content.append("Status: NOT COMPLETED")

                content.append(
                    Button(
                        "Mark Complete",
                        "complete_workout",
                        [Argument("workout_index", index)]
                    )
                )

            content.append(
                Button(
                    "Edit Workout",
                    "edit_workout",
                    [Argument("workout_index", index)]
                )
            )

            content.append(
                Button(
                    "Delete Workout",
                    "delete_workout",
                    [Argument("workout_index", index)]
                )
            )

            content.append(HorizontalRule())

    content.extend([
        Button("Add New Workout", "new_workout"),
        Button("View Progress", "progress"),
        Button("Home", "index")
    ])

    return Page(state, content)


# EDIT WORKOUT

@route
def edit_workout(state: State,
                 workout_index: int) -> Page:

    workout = state.workouts[workout_index]

    return Page(state, [
        Header("EDIT WORKOUT"),

        "Workout Name:",
        TextBox("name", workout.name),

        "Muscle Group:",
        SelectBox("muscle_group", MUSCLE_GROUPS,
                  workout.muscle_group),

        "Duration:",
        TextBox("duration", str(workout.duration)),

        "Workout Day:",
        SelectBox("day", DAYS, workout.day),

        Button(
            "Save Changes",
            "save_workout",
            [Argument("workout_index", workout_index)]
        ),

        Button("Cancel", "view_workouts")
    ])


@route
def save_workout(state: State,
                 workout_index: int,
                 name: str, muscle_group: str,
                 duration: int, day: str) -> Page:

    if name.strip() == "" or duration <= 0:
        return Page(state, [
            Header("Invalid Information"),
            "Enter a workout name and valid duration.",
            Button(
                "Try Again",
                "edit_workout",
                [Argument("workout_index", workout_index)]
            )
        ])

    workout = state.workouts[workout_index]

    workout.name = name
    workout.muscle_group = muscle_group
    workout.duration = duration
    workout.day = day

    return view_workouts(state)


# COMPLETE WORKOUT

@route
def complete_workout(state: State,
                     workout_index: int) -> Page:

    if 0 <= workout_index < len(state.workouts):
        state.workouts[workout_index].completed = True

    return view_workouts(state)


# DELETE WORKOUT

@route
def delete_workout(state: State,
                   workout_index: int) -> Page:

    if 0 <= workout_index < len(state.workouts):
        state.workouts.pop(workout_index)

    return view_workouts(state)


# PROGRESS PAGE

@route
def progress(state: State) -> Page:

    completed_count = 0
    total_minutes = 0
    history = []

    for workout in state.workouts:

        if workout.completed:
            completed_count += 1
            total_minutes += workout.duration
            history.append(workout.name + " - " + workout.day)

    percentage = int(
        completed_count / state.weekly_goal * 100
    )

    if percentage > 100:
        percentage = 100

    if completed_count >= state.weekly_goal:
        message = "Congratulations! You reached your workout goal!"
    else:
        remaining = state.weekly_goal - completed_count
        message = (
            "You need " + str(remaining)
            + " more completed workouts to reach your goal."
        )

    content = [
        Header("MY FITNESS PROGRESS"),


        Header("WORKOUT GOAL"),

        "Completed Workouts: " + str(completed_count),

        "Weekly Goal: " + str(state.weekly_goal),

        "Progress: " + str(percentage) + "%",

        message,


        Header("OVERALL STATISTICS"),

        "Total Completed Workouts: " + str(completed_count),

        "Total Workout Time: " + str(total_minutes) + " minutes",


        Header("WORKOUT HISTORY")
    ]

    if len(history) == 0:
        content.append("No completed workouts yet.")
    else:
        for workout in history:
            content.append(workout)

    content.extend([
        Button("View Workouts", "view_workouts"),
        Button("Add Workout", "new_workout"),
        Button("Home", "index")
    ])

    return Page(state, content)


# START WEBSITE

if __name__ == "__main__":
    start_server(State("", "", [], 3, []))

