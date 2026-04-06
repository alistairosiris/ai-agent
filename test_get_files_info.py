from functions.get_files_info import get_files_info


def test():
    cases = [
        ("calculator", ".", "current"),
        ("calculator", "pkg", "'pkg'"),
        ("calculator", "/bin", "'/bin'"),
        ("calculator", "../", "'../'")
    ]

    for test in cases:
        print(f"Result for {test[2]} directory:")
        print(get_files_info(test[0], test[1]))


if __name__ == "__main__":
    test()
