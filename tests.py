from functions.get_files_info import get_files_info
from functions.get_file_content import get_file_content
from functions.write_file import write_file
from functions.run_python_file import run_python_file

def tests():
    tests = []
    tests.append(run_python_file("calculator", "main.py"))
    tests.append(run_python_file("calculator", "main.py", ["3 + 5"]))
    tests.append(run_python_file("calculator", "tests.py"))
    tests.append(run_python_file("calculator", "../main.py"))
    tests.append(run_python_file("calculator", "nonexistent.py"))
    # tests.append(write_file("calculator", "lorem.txt", "wait, this isn't lorem ipsum"))
    # tests.append(write_file("calculator", "pkg/morelorem.txt", "lorem ipsum dolor sit amet"))
    # tests.append(write_file("calculator", "/tmp/temp.txt", "this should not be allowed"))
    # tests.append(get_file_content("calculator", "lorem.txt"))
    # tests.append(get_file_content("calculator", "main.py"))
    # tests.append(get_file_content("calculator", "pkg/calculator.py"))
    # tests.append(get_file_content("calculator", "/bin/cat"))
    # tests.append(get_file_content("calculator", "pkg/does_not_exist.py"))
    # tests.append(get_files_info("calculator", "."))
    # tests.append(get_files_info("calculator", "pkg"))
    # tests.append(get_files_info("calculator", "/bin"))
    # tests.append(get_files_info("calculator", "../"))
    for result in tests:
        print("\n" + result)

if __name__ == "__main__":
    tests()
