// Лабораторная работа №3. Статический стек на основе массива.
// Стек оформлен простыми структурами (Element и StaticStack) и свободными
// функциями, которые принимают структуру по ссылке.
//
// Каждый элемент имеет уникальный ключ типа char и значение. Ключ вводит
// пользователь при добавлении; функция push проверяет уникальность ключа
// и не позволяет добавить элемент с уже занятым ключом.
//
// Удаление по значению выполняется с выбором: при нескольких одинаковых
// значениях программа выводит список совпадений с ключами и позволяет
// пользователю выбрать нужный элемент. Переполнение и удаление из
// пустого стека обрабатываются.

#include <iostream>
#include <limits>
#include <string>
#include <windows.h>

// Предварительное объявление функций ввода (определены ниже).
int readInt(const std::string& prompt);
char readKey(const std::string& prompt);

// Ёмкость стека.
const int MAX_SIZE = 10;

// Элемент статического стека.
struct Element {
    char key;      // уникальный ключ элемента
    int value;     // значение элемента
};

// Статический стек: массив элементов и служебные поля.
struct StaticStack {
    Element data[MAX_SIZE];   // массив элементов
    int top;                  // индекс вершины, -1 — стек пуст
};

// Создание пустого стека.
void init(StaticStack& stack) {
    stack.top = -1;
}

// Проверка стека на пустоту.
bool isEmpty(const StaticStack& stack) {
    return stack.top == -1;
}

// Проверка переполнения стека.
bool isFull(const StaticStack& stack) {
    return stack.top == MAX_SIZE - 1;
}

// Количество элементов: индекс вершины плюс один.
int count(const StaticStack& stack) {
    return stack.top + 1;
}

// Ёмкость стека.
int capacity() {
    return MAX_SIZE;
}

// Проверка, занят ли ключ: поиск по ключу во всех ячейках.
bool hasKey(const StaticStack& stack, char key) {
    for (int i = stack.top; i >= 0; --i) {
        if (stack.data[i].key == key) {
            return true;
        }
    }
    return false;
}

// Добавление элемента. Ключ вводит пользователь; если ключ уже занят,
// элемент не добавляется и возвращается false. Возвращает true при успехе.
bool push(StaticStack& stack, char key, int value) {
    if (isFull(stack) || hasKey(stack, key)) {
        return false;
    }
    ++stack.top;
    stack.data[stack.top] = Element{key, value};
    return true;
}

// Удаление элемента с вершины. Возвращает false, если стек пуст.
bool pop(StaticStack& stack, char& key, int& value) {
    if (isEmpty(stack)) {
        return false;
    }
    key = stack.data[stack.top].key;
    value = stack.data[stack.top].value;
    --stack.top;
    return true;
}

// Поиск элемента по уникальному ключу.
// Возвращает значение и позицию (с единицы от вершины).
bool findByKey(const StaticStack& stack, char key, int& value, int& position) {
    for (int i = stack.top; i >= 0; --i) {
        if (stack.data[i].key == key) {
            value = stack.data[i].value;
            position = stack.top - i + 1;
            return true;
        }
    }
    return false;
}

// Поиск всех элементов с заданным значением.
// Выводит нумерованный список совпадений (ключ, значение, позиция)
// и возвращает количество найденных элементов.
int findAll(const StaticStack& stack, int value) {
    int found = 0;
    for (int i = stack.top; i >= 0; --i) {
        if (stack.data[i].value == value) {
            ++found;
            std::cout << "  " << found << ") ключ '" << stack.data[i].key
                      << "', значение " << stack.data[i].value << ", позиция "
                      << (stack.top - i + 1) << "\n";
        }
    }
    return found;
}

// Удаление элемента по его уникальному ключу из произвольной позиции.
// Оставшиеся элементы сдвигаются к началу активной части.
// Возвращает false, если элемент с таким ключом не найден.
bool removeByKey(StaticStack& stack, char key) {
    int index = -1;
    for (int i = stack.top; i >= 0; --i) {
        if (stack.data[i].key == key) {
            index = i;
            break;
        }
    }
    if (index == -1) {
        return false;
    }
    for (int i = index; i < stack.top; ++i) {
        stack.data[i] = stack.data[i + 1];
    }
    --stack.top;
    return true;
}

// Удаление элемента по значению с выбором экземпляра.
// Если найдено несколько одинаковых значений, выводится список совпадений
// с ключами и пользователь выбирает номер нужного элемента.
bool deleteByValue(StaticStack& stack, int value) {
    char keys[MAX_SIZE];
    int matches = 0;
    for (int i = stack.top; i >= 0; --i) {
        if (stack.data[i].value == value) {
            keys[matches] = stack.data[i].key;
            ++matches;
            std::cout << "  " << matches << ") ключ '" << stack.data[i].key
                      << "', значение " << stack.data[i].value << ", позиция "
                      << (stack.top - i + 1) << "\n";
        }
    }
    if (matches == 0) {
        return false;
    }
    if (matches == 1) {
        return removeByKey(stack, keys[0]);
    }
    int choice = readInt("Выберите номер элемента для удаления (0 - отмена): ");
    if (choice < 1 || choice > matches) {
        std::cout << "Удаление отменено (неверный номер).\n";
        return false;
    }
    return removeByKey(stack, keys[choice - 1]);
}

// Поиск максимального значения. Возвращает false, если стек пуст.
bool max(const StaticStack& stack, int& result) {
    if (isEmpty(stack)) {
        return false;
    }
    result = stack.data[0].value;
    for (int i = 1; i <= stack.top; ++i) {
        if (stack.data[i].value > result) {
            result = stack.data[i].value;
        }
    }
    return true;
}

// Очистка: вершина переносится в начало массива.
void clear(StaticStack& stack) {
    stack.top = -1;
}

// Вывод стека от вершины к дну в формате [ключ] значение.
void print(const StaticStack& stack) {
    if (isEmpty(stack)) {
        std::cout << "Стек пуст.\n";
        return;
    }
    std::cout << "Вершина -> ";
    for (int i = stack.top; i >= 0; --i) {
        std::cout << "[" << stack.data[i].key << "] " << stack.data[i].value;
        if (i > 0) {
            std::cout << " -> ";
        }
    }
    std::cout << " -> дно\n";
}

// Ввод целого числа с защитой от некорректного ввода.
int readInt(const std::string& prompt) {
    int value = 0;
    while (true) {
        std::cout << prompt;
        if (std::cin >> value) {
            std::cin.ignore(std::numeric_limits<std::streamsize>::max(), '\n');
            return value;
        }
        std::cin.clear();
        std::cin.ignore(std::numeric_limits<std::streamsize>::max(), '\n');
        std::cout << "Ошибка: введите целое число.\n";
    }
}

// Ввод ключа (одного символа) с защитой от некорректного ввода.
char readKey(const std::string& prompt) {
    std::string token;
    while (true) {
        std::cout << prompt;
        if (std::cin >> token && !token.empty()) {
            break;
        }
        std::cin.clear();
        std::cin.ignore(std::numeric_limits<std::streamsize>::max(), '\n');
        std::cout << "Ошибка: введите ключ (один символ).\n";
    }
    return token[0];
}

// Вывод меню программы.
void printMenu() {
    std::cout << "\n========== СТАТИЧЕСКИЙ СТЕК ===========\n"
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

    StaticStack stack;
    init(stack);
    std::cout << "Стек создан. Ёмкость: " << capacity()
              << ", количество элементов: " << count(stack) << "\n";

    int choice = -1;
    while (choice != 0) {
        printMenu();
        choice = readInt("Выберите пункт меню: ");

        switch (choice) {
        case 1:
            if (isEmpty(stack)) {
                std::cout << "Стек пуст.\n";
            } else {
                std::cout << "Стек не пуст. Количество элементов: "
                          << count(stack) << " из " << capacity() << "\n";
            }
            break;

        case 2: {
            int value = readInt("Введите значение: ");
            while (true) {
                char key = readKey("Введите уникальный ключ (один символ): ");
                if (push(stack, key, value)) {
                    std::cout << "Элемент добавлен. Ключ: '" << key
                              << "', значение: " << value << "\n";
                    break;
                }
                if (isFull(stack)) {
                    std::cout << "Ошибка: стек переполнен (ёмкость "
                              << capacity() << ").\n";
                    break;
                }
                std::cout << "Ошибка: ключ '" << key
                          << "' уже занят. Повторите ввод.\n";
            }
            break;
        }

        case 3: {
            char key = 0;
            int value = 0;
            if (pop(stack, key, value)) {
                std::cout << "Удалён элемент: ключ '" << key
                          << "', значение " << value << "\n";
            } else {
                std::cout << "Ошибка: стек пуст, удаление невозможно.\n";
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
                std::cout << "Ключ '" << key << "' найден: значение " << value
                          << ", позиция " << pos << "\n";
            } else {
                std::cout << "Элемент с ключом '" << key << "' не найден.\n";
            }
            break;
        }

        case 6: {
            int value = readInt("Введите значение для поиска: ");
            int found = findAll(stack, value);
            if (found == 0) {
                std::cout << "Элементов со значением " << value
                          << " не найдено.\n";
            } else {
                std::cout << "Найдено совпадений: " << found << "\n";
            }
            break;
        }

        case 7: {
            int maximum = 0;
            if (max(stack, maximum)) {
                std::cout << "Максимальное значение: " << maximum << "\n";
            } else {
                std::cout << "Стек пуст, максимум не определён.\n";
            }
            break;
        }

        case 8:
            std::cout << "Количество элементов: " << count(stack)
                      << " из " << capacity() << "\n";
            break;

        case 9:
            clear(stack);
            std::cout << "Стек очищен. Количество элементов: "
                      << count(stack) << "\n";
            break;

        case 10: {
            int value = readInt("Введите значение для удаления: ");
            if (!deleteByValue(stack, value)) {
                std::cout << "Элементов со значением " << value
                          << " не найдено или удаление отменено.\n";
            }
            break;
        }

        case 0:
            std::cout << "Программа завершена.\n";
            break;

        default:
            std::cout << "Ошибка: пункта с таким номером нет.\n";
            break;
        }
    }

    return 0;
}
