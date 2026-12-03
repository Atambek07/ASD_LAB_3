// Лабораторная работа №3. Динамический связный стек.
// Реализация стека на односвязном списке с динамическим выделением памяти.
// Стек оформлен простыми структурами (Node и DynamicStack) и свободными
// функциями, которые принимают структуру по ссылке.
//
// Каждый элемент имеет уникальный ключ типа char и значение. Ключ вводит
// пользователь при добавлении; функция push проверяет уникальность ключа и
// не позволяет добавить элемент с уже занятым ключом.
//
// Принцип работы: LIFO (Last In - First Out). Вершина стека хранится в
// указателе top. Удаление по значению выполняется с выбором: при нескольких
// одинаковых значениях программа выводит список совпадений с ключами и
// позволяет пользователю выбрать нужный элемент.

#include <iostream>
#include <string>
#include <windows.h>

using namespace std;

// Предварительное объявление функций ввода (определены ниже).
int readInt(const string& prompt);
char readKey(const string& prompt);

// Узел (звено) динамического стека.
struct Node {
    char key;      // уникальный ключ элемента
    int data;      // информационное поле (значение)
    Node* next;    // указатель на следующий узел
};

// Динамический стек на основе односвязного списка.
struct DynamicStack {
    Node* top;     // указатель на вершину стека
};

// Создание пустого стека.
void init(DynamicStack& stack) {
    stack.top = nullptr;
}

// Проверка стека на пустоту.
bool isEmpty(const DynamicStack& stack) {
    return stack.top == nullptr;
}

// Проверка, занят ли ключ: поиск по ключу во всех узлах стека.
bool hasKey(const DynamicStack& stack, char key) {
    for (const Node* p = stack.top; p != nullptr; p = p->next) {
        if (p->key == key) {
            return true;
        }
    }
    return false;
}

// Добавление элемента в вершину. Ключ вводит пользователь; если ключ уже
// занят, элемент не добавляется и возвращается false.
bool push(DynamicStack& stack, char key, int value) {
    if (hasKey(stack, key)) {
        return false;
    }
    Node* node = new Node{key, value, stack.top};
    stack.top = node;
    return true;
}

// Удаление элемента с вершины. Возвращает false, если стек пуст.
bool pop(DynamicStack& stack, char& key, int& value) {
    if (isEmpty(stack)) {
        return false;
    }
    Node* removed = stack.top;
    key = removed->key;
    value = removed->data;
    stack.top = removed->next;
    delete removed;
    return true;
}

// Поиск элемента по уникальному ключу.
// Возвращает значение и позицию (с единицы от вершины).
bool findByKey(const DynamicStack& stack, char key, int& value, int& position) {
    int pos = 1;
    for (const Node* p = stack.top; p != nullptr; p = p->next, ++pos) {
        if (p->key == key) {
            value = p->data;
            position = pos;
            return true;
        }
    }
    return false;
}

// Поиск всех элементов с заданным значением.
// Выводит нумерованный список совпадений (ключ, значение, позиция)
// и возвращает количество найденных элементов.
int findAll(const DynamicStack& stack, int value) {
    int found = 0;
    int pos = 1;
    for (const Node* p = stack.top; p != nullptr; p = p->next, ++pos) {
        if (p->data == value) {
            ++found;
            cout << "  " << found << ") ключ '" << p->key << "', значение "
                      << p->data << ", позиция " << pos << "\n";
        }
    }
    return found;
}

// Удаление элемента по его уникальному ключу из произвольной позиции.
bool removeByKey(DynamicStack& stack, char key) {
    if (isEmpty(stack)) {
        return false;
    }
    if (stack.top->key == key) {
        Node* removed = stack.top;
        stack.top = removed->next;
        delete removed;
        return true;
    }
    for (Node* p = stack.top; p->next != nullptr; p = p->next) {
        if (p->next->key == key) {
            Node* removed = p->next;
            p->next = removed->next;
            delete removed;
            return true;
        }
    }
    return false;
}

// Удаление элемента по значению с выбором экземпляра.
// Если найдено несколько одинаковых значений, выводится список совпадений
// с ключами и пользователь выбирает номер нужного элемента.
bool deleteByValue(DynamicStack& stack, int value) {
    int matches = 0;
    int pos = 1;
    for (const Node* p = stack.top; p != nullptr; p = p->next, ++pos) {
        if (p->data == value) {
            ++matches;
            cout << "  " << matches << ") ключ '" << p->key
                      << "', значение " << p->data << ", позиция " << pos << "\n";
        }
    }
    if (matches == 0) {
        return false;
    }
    if (matches == 1) {
        for (const Node* p = stack.top; p != nullptr; p = p->next) {
            if (p->data == value) {
                return removeByKey(stack, p->key);
            }
        }
    }

    int choice = readInt("Выберите номер элемента для удаления (0 - отмена): ");
    if (choice < 1 || choice > matches) {
        cout << "Удаление отменено (неверный номер).\n";
        return false;
    }

    int currentMatch = 0;
    for (const Node* p = stack.top; p != nullptr; p = p->next) {
        if (p->data == value) {
            ++currentMatch;
            if (currentMatch == choice) {
                return removeByKey(stack, p->key);
            }
        }
    }
    return false;
}

// Поиск максимального значения. Возвращает false, если стек пуст.
bool findMax(const DynamicStack& stack, int& result) {
    if (isEmpty(stack)) {
        return false;
    }
    result = stack.top->data;
    for (const Node* p = stack.top->next; p != nullptr; p = p->next) {
        if (p->data > result) {
            result = p->data;
        }
    }
    return true;
}

// Количество элементов (подсчёт обходом списка).
int count(const DynamicStack& stack) {
    int n = 0;
    for (const Node* p = stack.top; p != nullptr; p = p->next) {
        ++n;
    }
    return n;
}

// Очистка стека: освобождение памяти всех узлов.
void clear(DynamicStack& stack) {
    while (stack.top != nullptr) {
        Node* p = stack.top;
        stack.top = stack.top->next;
        delete p;
    }
}

// Вывод стека от вершины к дну в формате [ключ] значение.
void print(const DynamicStack& stack) {
    if (isEmpty(stack)) {
        cout << "Стек пуст.\n";
        return;
    }
    cout << "Вершина -> ";
    for (const Node* p = stack.top; p != nullptr; p = p->next) {
        cout << "[" << p->key << "] " << p->data;
        if (p->next != nullptr) {
            cout << " -> ";
        }
    }
    cout << " -> NULL\n";
}

// Ввод целого числа с защитой от некорректного ввода.
int readInt(const string& prompt) {
    int value = 0;
    while (true) {
        cout << prompt;
        if (cin >> value) {
            cin.ignore(1000, '\n');
            return value;
        }
        cin.clear();
        cin.ignore(1000, '\n');
        cout << "Ошибка: введите целое число.\n";
    }
}

// Ввод ключа (одного символа) с защитой от некорректного ввода.
char readKey(const string& prompt) {
    string token;
    while (true) {
        cout << prompt;
        if (cin >> token && !token.empty()) {
            break;
        }
        cin.clear();
        cin.ignore(1000, '\n');
        cout << "Ошибка: введите ключ (один символ).\n";
    }
    return token[0];
}

// Вывод меню программы.
void printMenu() {
    cout << "\n========== ДИНАМИЧЕСКИЙ СТЕК ==========\n"
              << "1. Проверить, пуст ли стек\n"
              << "2. Добавить элемент в вершину (ключ + значение)\n"
              << "3. Удалить элемент с вершины\n"
              << "4. Вывести стек\n"
              << "5. Поиск по уникальному ключу\n"
              << "6. Поиск по значению (все совпадения)\n"
              << "7. Максимальное значение\n"
              << "8. Количество элементов\n"
              << "9. Очистить стек\n"
              << "10. Удалить элемент по значению (с выбором)\n"
              << "0. Выход\n"
              << "=======================================\n";
}

int main() {
    SetConsoleOutputCP(CP_UTF8);
    SetConsoleCP(CP_UTF8);

    DynamicStack stack;
    init(stack);
    cout << "Стек создан. Количество элементов: " << count(stack) << "\n";

    int choice = -1;
    while (choice != 0) {
        printMenu();
        choice = readInt("Выберите пункт меню: ");

        switch (choice) {
        case 1:
            if (isEmpty(stack)) {
                cout << "Стек пуст.\n";
            } else {
                cout << "Стек не пуст. Количество элементов: "
                          << count(stack) << "\n";
            }
            break;

        case 2: {
            int value = readInt("Введите значение: ");
            while (true) {
                char key = readKey("Введите уникальный ключ (один символ): ");
                if (push(stack, key, value)) {
                    cout << "Элемент добавлен. Ключ: '" << key
                              << "', значение: " << value << "\n";
                    break;
                }
                cout << "Ошибка: ключ '" << key
                          << "' уже занят. Повторите ввод.\n";
            }
            break;
        }

        case 3: {
            char key = 0;
            int value = 0;
            if (pop(stack, key, value)) {
                cout << "Удалён элемент: ключ '" << key
                          << "', значение " << value << "\n";
            } else {
                cout << "Ошибка: стек пуст, удаление невозможно.\n";
            }
            break;
        }

        case 4:
            print(stack);
            break;

        case 5: {
            char key = readKey("Введите уникальный ключ: ");
            int value = 0;
            int pos = 0;
            if (findByKey(stack, key, value, pos)) {
                cout << "Ключ '" << key << "' найден: значение " << value
                          << ", позиция " << pos << "\n";
            } else {
                cout << "Элемент с ключом '" << key << "' не найден.\n";
            }
            break;
        }

        case 6: {
            int value = readInt("Введите значение для поиска: ");
            int found = findAll(stack, value);
            if (found == 0) {
                cout << "Элементов со значением " << value
                          << " не найдено.\n";
            } else {
                cout << "Найдено совпадений: " << found << "\n";
            }
            break;
        }

        case 7: {
            int maximum = 0;
            if (findMax(stack, maximum)) {
                cout << "Максимальное значение: " << maximum << "\n";
            } else {
                cout << "Стек пуст, максимум не определён.\n";
            }
            break;
        }

        case 8:
            cout << "Количество элементов: " << count(stack) << "\n";
            break;

        case 9:
            clear(stack);
            cout << "Стек очищен. Количество элементов: "
                      << count(stack) << "\n";
            break;

        case 10: {
            int value = readInt("Введите значение для удаления: ");
            if (!deleteByValue(stack, value)) {
                cout << "Элементов со значением " << value
                          << " не найдено или удаление отменено.\n";
            }
            break;
        }

        case 0:
            cout << "Программа завершена.\n";
            break;

        default:
            cout << "Ошибка: пункта с таким номером нет.\n";
            break;
        }
    }

    clear(stack);
    return 0;
}
