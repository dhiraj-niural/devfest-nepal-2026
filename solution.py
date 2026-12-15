from challenge import check


def save_verified(session_id, save, read_agenda):
    for attempt in range(2):
        save(session_id)
        if session_id in read_agenda():
            return True
    return False


if __name__ == "__main__":
    check(save_verified)
