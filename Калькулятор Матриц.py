from __future__ import annotations

class MatrixError(Exception):
    """Исключение для ошибок при работе с матрицами."""
    pass

class Matrix:
    """Базовый класс для представления прямоугольной матрицы и операций над ней."""   

    def __init__(self, data: list[list[float]]) -> None:
        if not data or not data[0]:
            raise MatrixError('Матрица не может быть пустой!')
        columns = len(data[0])
        if any(len(row) != columns for row in data):
            raise MatrixError('Все строки должны иметь одинаковую длину')
        self._data: list[list[float]] = [list(map(float, row)) for row in data]

    @property
    def rows(self) -> int:
        """Возвращает количество строк матрицы."""
        return len(self._data)
    
    @property
    def columns(self) -> int:
        """Возвращает количество столбцов матрицы."""
        return len(self._data[0])

    def get(self, row: int, column: int) -> float:
        """Возвращает элемент матрицы по индексам строки и столбца."""
        if not( 0 <= row < self.rows and 0 <= column < self.columns):
            raise MatrixError('Индекс выходит за пределы матрицы')
        return self._data[row][column]

    def set(self, row: int, column: int, value: float) -> None:
        """Устанавливает новое значение элемента по индексам строки и столбца."""
        if not( 0 <= row < self.rows and 0 <= column < self.columns):
            raise MatrixError('Индекс выходит за пределы матрицы')
        self._data[row][column] = float(value)

    @classmethod
    def zeros(cls, rows: int, columns: int) -> Matrix:
        """Создаёт нулевую матрицу заданного размера."""
        if rows <= 0 or columns <= 0:
            raise MatrixError('Размеры должны быть положительными')
        return cls([[0.0] * columns for i in range(rows)])

    @classmethod
    def identity(cls, n: int) -> SquareMatrix:
        """Создаёт единичную квадратную матрицу размера n x n."""
        if n <= 0:
            raise MatrixError('Размеры должны быть положительными')
        data =[[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
        return SquareMatrix(data)

    def _wrap(self, data: list[list[float]], other: object = None) -> Matrix:
        if isinstance(self, SquareMatrix) and isinstance(other, SquareMatrix) and len(data) == len(data[0]):
            return SquareMatrix(data)
        return Matrix(data)

    def __add__(self, other: Matrix) -> Matrix:
        if not isinstance(other, Matrix):
            raise MatrixError("Складывать можно только матрицы.")
        if (self.rows, self.columns) != (other.rows, other.columns):
            raise MatrixError("Для сложения размеры матриц должны совпадать.")
        res = [[self._data[i][j] + other._data[i][j] for j in range(self.columns)] for i in range(self.rows)]
        return self._wrap(res, other)

    def __sub__(self, other: Matrix) -> Matrix:
        if not isinstance(other, Matrix):
            raise MatrixError("Вычитать можно только матрицы.")
        if (self.rows, self.columns) != (other.rows, other.columns):
            raise MatrixError("Для вычитания размеры матриц должны совпадать.")
        res = [[self._data[i][j] - other._data[i][j] for j in range(self.columns)] for i in range(self.rows)]
        return self._wrap(res, other)

    def __mul__(self, other: float) -> Matrix:
        if not isinstance(other, (int, float)):
            raise MatrixError("Множитель должен быть числом")
        res = [[el * other for el in row] for row in self._data]
        return self._wrap(res, self)

    def __matmul__(self, other: Matrix) -> Matrix:
        if not isinstance(other, Matrix):
            raise MatrixError("Множитель должен быть матрицей")
        if self.columns != other.rows:
            raise MatrixError("Количество столбцов первой матрицы не равно количеству строк второй.")
        res = [[sum(self._data[i][k] * other._data[k][j] for k in range(self.columns)) for j in range(other.columns)] for i in range(self.rows)]
        return self._wrap(res, other)

    def transpose(self) -> Matrix:
        """Возвращает транспонированную матрицу."""
        res = [[self._data[i][j] for i in range(self.rows)] for j in range(self.columns)]
        return self._wrap(res, self)

    def __str__(self) -> str:
        return "\n".join("".join(f"{x:8.2f}" for x in row) for row in self._data)
    
class SquareMatrix(Matrix):
    """Класс квадратной матрицы, поддерживающий вычисление определителя."""

    def __init__(self, data: list[list[float]]) -> None:
        super().__init__(data)
        if self.rows != self.columns:
            raise MatrixError("Матрица должна быть квадратной.")
        
    def det(self) -> float:
        """Вычисляет определитель квадратной матрицы методом разложения по первой строке."""
        n = self.rows
        a = self._data
        if n == 1:
            return a[0][0]
        if n == 2:
            return a[0][0] * a[1][1] - a[0][1] * a[1][0]
        total = 0.0
        for column in range(n):
            minor_data = [row[:column] + row[column + 1:] for row in a[1:]]
            minor = SquareMatrix(minor_data)
            sign = 1 if column % 2 == 0 else -1
            total += sign * a[0][column] * minor.det()
        return total

class MatrixCalculator:
    """Консольный интерфейс для взаимодействия с пользователем и расчёта матриц."""
    
    def read_matrix(self, title: str = "матрицы") -> Matrix:
        """Считывает размеры и элементы матрицы с клавиатуры."""
        print(f"\nВвод {title}:")
        rows = int(input("Количество строк: "))
        columns = int(input("Количество столбцов: "))
        if rows <= 0 or columns <= 0:
            raise MatrixError("Размеры должны быть положительными.")
        data: list[list[float]] = []
        for i in range(rows):
            row = [float(x) for x in input(f"Строка {i + 1}: ").split()]
            if len(row) != columns:
                raise MatrixError(f"Ожидалось чисел: {columns}.")
            data.append(row)
        return SquareMatrix(data) if rows == columns else Matrix(data)

    def run(self) -> None:
        """Запускает главный цикл консольного меню калькулятора."""
        menu = """
==== КАЛЬКУЛЯТОР МАТРИЦ ====
1. Сложение матриц
2. Вычитание матриц
3. Умножение матриц
4. Умножение матрицы на число
5. Транспонирование матрицы
6. Вычисление определителя
7. Создать нулевую матрицу
8. Создать единичную матрицу
---------------------------------------------------------------------------------------------------------
0. Выход
"""
        while True:
            print(menu) 
            choice = input("Выберите операцию: ").strip()
            try:
                if choice == "0":
                    break
                elif choice == "1":
                    print("Результат:\n", self.read_matrix("A") + self.read_matrix("B"), sep="")
                elif choice == "2":
                    print("Результат:\n", self.read_matrix("A") - self.read_matrix("B"), sep="")
                elif choice == "3":
                    print("Результат:\n", self.read_matrix("A") @ self.read_matrix("B"), sep="")
                elif choice == "4":
                    m = self.read_matrix()
                    k = float(input("Введите число: "))
                    print("Результат:\n", m * k, sep="")
                elif choice == "5":
                    print("Результат:\n", self.read_matrix().transpose(), sep="")
                elif choice == "6":
                    m = self.read_matrix()  
                    if not isinstance(m, SquareMatrix):
                        raise MatrixError("Определитель только для квадратных матриц.") 
                    print(f"Определитель: {m.det()}")
                elif choice == "7": 
                    r, c = int(input("Строки: ")), int(input("Столбцы: "))
                    print(Matrix.zeros(r, c))
                elif choice == "8": 
                    n = int(input("Размер N: "))
                    print(Matrix.identity(n))
                else:
                    print("Такого пункта не существует")
            except (MatrixError, ValueError) as e:
                print(f"Ошибка: {e}")
                    
if __name__ == "__main__":
    MatrixCalculator().run()
