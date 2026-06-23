"""
CS3810: Principles of Database Systems
Instructor: Thyago Mota
Student:
Description: A simple FMS for projects
"""

import os
from typing import Any

PRJ_FILE_NAME = "projects.csv"
EMP_FILE_NAME = "employees.csv"


class Entity:
    """
    models an entity's interface with a key
    """

    def get_key(self) -> Any:
        """
        defines a method to return an entity's key (used for search purposes)
        """
        pass


class Employee(Entity):
    """
    models an employee entity with id, name, and department
    """

    def __init__(self, id, name, department) -> None:
        self.__id = id
        self.__name = name
        self.__department = department

    def get_key(self):
        """
        an employee's id is defined as the entity's key
        """
        return self.__id

    def __str__(self) -> str:
        """
        returns a string representation of an employee object in csv style
        """
        return f'{self.__id},{self.__name},{self.__department}'


class Project(Entity):
    """
    models a project entity with title, start and end dates, budget,
    and one or more employees
    """

    def __init__(self, title, start, end, budget, employees) -> None:
        self.__title = title
        self.__start = start
        self.__end = end
        self.__budget = budget
        self.__employees = employees

    def get_key(self):
        """
        a project's title is defined as the entity's key
        """
        return self.__title
    
    def get_employees(self) -> list: 
        return self.__employees

    def __str__(self) -> str:
        """
        returns a string representation of a project object in csv style
        """
        return f'{self.__title},{self.__start},{self.__end},{self.__budget}'


class CRUD:
    """
    models a CRUD (Create, Read, Update, and Delete) interface
    """

    def create(self, entity) -> bool:
        """
        defines a method to create a new entity
        """
        pass

    def read(self, key) -> any:
        """
        defines a method to search for an entity by its key
        """
        pass

    def update(self, entity) -> bool:
        """
        defines a method to update an entity
        """
        pass

    def delete(self, key) -> bool:
        """
        defines a method to delete an entity by its key
        """
        pass


class ProjectCRUD(CRUD):
    """
    models a CRUD for project entities
    """

    def create(self, entity) -> bool:
        """
        a project entity should only be created if it does not exist
        """
        key = entity.get_key()
        result = False
        if not self.read(key):
            with open(os.path.join('db', PRJ_FILE_NAME), "a") as prj_file:
                prj_file.write(str(entity) + '\n')
                if not os.path.exists(os.path.join("db", key)):
                    os.mkdir(os.path.join("db", key))
                with open(os.path.join("db", key, EMP_FILE_NAME), "w") as emp_file:
                    for emp in entity.get_employees():
                        emp_file.write(str(emp) + '\n')
                result = True
        return result

    """
    TODO #1:
        * open db/projects.csv for reading
        * perform a linear search for the project using the provided key
        * if the project is found, return it (including the project's employees)
        * else, return None
    """
    def read(self, key) -> Project:
        try:
            with open(os.path.join("db", PRJ_FILE_NAME), "r") as prj_file:
                for line in prj_file:
                    line = line.strip()
                    if line == "":
                        continue
                    cols = line.split(",")
                    title = cols[0]
                    if title == key:
                        employees = []
                        try:
                            with open(os.path.join("db", title, EMP_FILE_NAME), "r") as emp_file:
                                for emp_line in emp_file:
                                    emp_line = emp_line.strip()
                                    if emp_line == "":
                                        continue
                                    emp_cols = emp_line.split(",")
                                    employee = Employee(int(emp_cols[0]), emp_cols[1], emp_cols[2])
                                    employees.append(employee)
                        except FileNotFoundError:
                            pass
                        return Project(title, cols[1], cols[2], int(cols[3]), employees)
        except FileNotFoundError:
            pass
        return None

    def delete(self, key) -> bool:
        result = False
        if self.read(key):
            try:
                with open(os.path.join("db", PRJ_FILE_NAME), "r") as file:
                    lines = file.readlines()
                with open(os.path.join("db", PRJ_FILE_NAME), "w") as file:
                    for line in lines:
                        line = line.strip()
                        cols = line.split(",")
                        title = cols[0]
                        if title == key:
                            continue
                        file.write(line + "\n")
            except Exception as e:
                print(f"Error occurred while deleting project: {e}")
            os.remove(os.path.join("db", key, EMP_FILE_NAME))
            os.rmdir(os.path.join("db", key))
            result = True
        return result


class DB:

    """
    TODO #2:
        * return the employee associated with the (given) id
        * if the employee is not found, return None
    """
    @staticmethod
    def find_employee(id):
        try:
            for project in os.listdir("db"):
                emp_file_path = os.path.join("db", project, EMP_FILE_NAME)
                if os.path.isfile(emp_file_path):
                    with open(emp_file_path, "r") as emp_file:
                        for line in emp_file:
                            line = line.strip()
                            if line == "":
                                continue
                            cols = line.split(",")
                            emp_id = int(cols[0])
                            if emp_id == id:
                                return Employee(emp_id, cols[1], cols[2])
        except FileNotFoundError:
            pass
        return None


def menu():
    print("1. Create")
    print("2. Read")
    print("3. Delete")
    print("4. Quit")

if __name__ == "__main__":

    prjCRUD = ProjectCRUD()
    while (True):
        menu()
        option = int(input("? "))
        if option == 1:
            title = input("title? ")
            start = input("start (yyyy-mm-dd)? ")
            end = input("end (yyyy-mm-dd)? ")
            budget = int(input("budget? "))
            employees = []
            print("Now enter employees (first is the manager)!")
            while True:
                line = input("id? ")
                if line == "":
                    break
                id = int(line)
                if DB.find_employee(id):
                    print('There is already an employee with id ' + str(id) + '!')
                else:
                    name = input("name? ")
                    department = input("department? ")
                    employee = Employee(id, name, department)
                    employees.append(employee)
            project = Project(title, start, end, budget, employees)
            if prjCRUD.create(project):
                print("New project successfully created!")
            else:
                print("Fail to create a new project!")
        elif option == 2:
            title = input("title? ")
            project = prjCRUD.read(title)
            if project:
                print(project)
                for emp in project.get_employees():
                    print('\t' + str(emp))
            else:
                print("Project not found!")
        elif option == 3:
            title = input("title? ")
            if prjCRUD.delete(title):
                print("Project succcessfully deleted!")
            else:
                print("Fail to delete project!")
        elif option == 4:
            break
        else:
            print("Invalid option!")
    print("Bye!")
