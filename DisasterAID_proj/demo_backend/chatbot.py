import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.neighbors import NearestNeighbors


from responses_final import CHATBOT_TREE_URDU

responses = []

def flatten(tree):
    for key, value in tree.items():
        if isinstance(value, dict):
            flatten(value)
        else:
            responses.append(value)

flatten(CHATBOT_TREE_URDU)

vectorizer = TfidfVectorizer()
X = vectorizer.fit_transform(responses)

knn = NearestNeighbors(n_neighbors=1, metric='cosine')
knn.fit(X)


def get_knn_response(user_input):

    user_vector = vectorizer.transform([user_input])
    distance, index = knn.kneighbors(user_vector)

    best_index = index[0][0]
    similarity = 1 - distance[0][0]

    return responses[best_index], similarity


def menu_mode():

    current = CHATBOT_TREE_URDU
    path = []

    while True:

        # If final answer
        if isinstance(current, str):
            print("\nChatbot:", current)
            return

        options = list(current.keys())

        print("\nAvailable options:")
        for i, option in enumerate(options):
            print(f"{i + 1}. {option}")

        print("\nType number OR 'back' OR 'exit'")
        choice = input("Your choice: ")

        if choice.lower() == "exit":
            return

        if choice.lower() == "back":
            if path:
                path.pop()
                current = CHATBOT_TREE_URDU
                for step in path:
                    current = current[step]
            continue

        try:
            index = int(choice) - 1
            selected = options[index]

            path.append(selected)
            current = current[selected]

        except:
            print("Invalid input, try again.")


def ai_mode():

    print("\n=== AI MODE (KNN) ===")
    print("Type 'exit' to go back\n")

    while True:

        user_input = input("You: ")

        if user_input.lower() == "exit":
            return

        response, score = get_knn_response(user_input)

        print("\nChatbot:", response)
        print("Similarity Score:", round(score, 3))
        print("-" * 50)


print("\n===== DISASTER ASSISTANCE =====")

while True:

    print("\nChoose Mode:")
    print("1. Menu Mode (Step-by-step)")
    print("2. AI Mode (Type question)")
    print("3. Exit")

    choice = input("\nEnter choice: ")

    if choice == "1":
        menu_mode()

    elif choice == "2":
        ai_mode()

    elif choice == "3":
        print("Goodbye!")
        break

    else:
        print("Invalid choice.")