import os

import torch
from torch import nn

from connect4.players.neural_player import MODEL_PATH, make_network
from generate_data import DATA_PATH

STEPS = 600
LEARNING_RATE = 0.01
CHECK_EVERY = 20


def accuracy(network, inputs, labels):
    scores = network(inputs)
    predictions = scores.argmax(dim=1)
    network_choices = predictions.tolist()
    teacher_choices = labels.tolist()
    correct = 0
    for index in range(len(teacher_choices)):
        if network_choices[index] == teacher_choices[index]:
            correct = correct + 1
    return correct / len(teacher_choices)


def main():
    torch.manual_seed(0)

    data = torch.load(DATA_PATH)
    train_inputs = data["train_inputs"]
    train_labels = data["train_labels"]
    val_inputs = data["val_inputs"]
    val_labels = data["val_labels"]
    print(f"Loaded {len(train_labels)} training and {len(val_labels)} validation examples")

    network = make_network()
    loss_fn = nn.CrossEntropyLoss()
    optimizer = torch.optim.Adam(network.parameters(), lr=LEARNING_RATE)

    os.makedirs("checkpoints", exist_ok=True)
    best_val_acc = 0.0

    for step in range(1, STEPS + 1):
        scores = network(train_inputs)
        loss = loss_fn(scores, train_labels)
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()

        if step % CHECK_EVERY == 0:
            train_acc = accuracy(network, train_inputs, train_labels)
            val_acc = accuracy(network, val_inputs, val_labels)
            loss_value = round(loss.item(), 3)
            train_percent = round(train_acc * 100, 1)
            val_percent = round(val_acc * 100, 1)
            message = f"step {step}: loss {loss_value}, agrees with teacher "
            message = message + f"{train_percent}% (training) / {val_percent}% (validation)"
            if val_acc > best_val_acc:
                best_val_acc = val_acc
                torch.save(network.state_dict(), MODEL_PATH)
                message = message + "  <- best so far, saved"
            print(message)

    best_percent = round(best_val_acc * 100, 1)
    print(f"Done. Best validation agreement: {best_percent}%. Network saved to {MODEL_PATH}")


if __name__ == "__main__":
    main()
