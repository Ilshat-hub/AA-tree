# aa_tree.py
import random
import time
import csv

class AANode:
    __slots__ = ('key', 'level', 'left', 'right')
    def __init__(self, key):
        self.key = key
        self.level = 1
        self.left = None
        self.right = None

class AATree:
    def __init__(self):
        self.root = None
        self.ops = 0

    def reset_ops(self):
        self.ops = 0

    def search(self, key):
        """Поиск элемента. Возвращает bool и количество операций."""
        self.reset_ops()
        node = self.root
        while node:
            self.ops += 1
            if key == node.key:
                return True
            node = node.left if key < node.key else node.right
        return False

    def insert(self, key):
        """Вставка элемента с балансировкой."""
        self.reset_ops()
        self.root = self._insert(self.root, key)

    def _insert(self, node, key):
        self.ops += 1
        if node is None:
            return AANode(key)
        if key < node.key:
            node.left = self._insert(node.left, key)
        elif key > node.key:
            node.right = self._insert(node.right, key)
        else:
            return node  # дубликат не вставляем

        node = self.skew(node)
        node = self.split(node)
        return node

    def delete(self, key):
        """Удаление элемента с восстановлением уровней."""
        self.reset_ops()
        self.root = self._delete(self.root, key)

    def _delete(self, node, key):
        self.ops += 1
        if node is None:
            return node
        if key < node.key:
            node.left = self._delete(node.left, key)
        elif key > node.key:
            node.right = self._delete(node.right, key)
        else:
            # узел с одним потомком или без
            if node.left is None or node.right is None:
                node = node.right if node.right else node.left
            else:
                # замена на наименьший в правом поддереве
                succ = node.right
                while succ.left:
                    succ = succ.left
                node.key = succ.key
                node.right = self._delete(node.right, succ.key)

        if node:
            node = self.decrease_level(node)
            node = self.skew(node)
            # каскадная балансировка правого поддерева
            if node.right:
                node.right = self.skew(node.right)
                if node.right.right:
                    node.right.right = self.skew(node.right.right)
            node = self.split(node)
            if node.right:
                node.right = self.split(node.right)
        return node

    # --- Балансировка ---
    def skew(self, t):
        """Правый поворот при горизонтальной левой ссылке."""
        if t and t.left and t.left.level == t.level:
            self.ops += 1
            l = t.left
            t.left = l.right
            l.right = t
            return l
        return t

    def split(self, t):
        """Левый поворот с повышением уровня при двух правых ссылках подряд."""
        if t and t.right and t.right.right and t.right.right.level == t.level:
            self.ops += 1
            r = t.right
            t.right = r.left
            r.left = t
            r.level += 1
            return r
        return t

    def decrease_level(self, t):
        """Снижение уровня при нарушении свойств AA-дерева."""
        left_lvl = t.left.level if t.left else 0
        right_lvl = t.right.level if t.right else 0
        should = min(left_lvl, right_lvl) + 1
        if should < t.level:
            self.ops += 1
            t.level = should
            if t.right and t.right.level > should:
                t.right.level = should
        return t

def run_benchmark():
    random.seed(2026)
    data = random.sample(range(1, 100000), 10000)

    tree = AATree()
    ins_res, src_res, del_res = [], [], []

    # 3. Вставка всех элементов с замерами
    for val in data:
        t0 = time.perf_counter()
        tree.insert(val)
        ins_res.append((time.perf_counter() - t0, tree.ops))

    # 4. Поиск 100 случайных элементов
    for val in random.sample(data, 100):
        t0 = time.perf_counter()
        tree.search(val)
        src_res.append((time.perf_counter() - t0, tree.ops))

    # 5. Удаление 1000 случайных элементов
    for val in random.sample(data, 1000):
        t0 = time.perf_counter()
        tree.delete(val)
        del_res.append((time.perf_counter() - t0, tree.ops))

    # 6. Сохранение и расчёт средних
    with open("aa_tree_metrics.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Operation", "Time_sec", "Ops_Count"])
        for t, o in ins_res: w.writerow(["Insert", t, o])
        for t, o in src_res: w.writerow(["Search", t, o])
        for t, o in del_res: w.writerow(["Delete", t, o])

    def avg(lst, idx):
        return sum(x[idx] for x in lst) / len(lst)

    print("   Средние метрики")
    print(f"Вставка:  {avg(ins_res, 0):.2e} с | {avg(ins_res, 1):.1f} операций")
    print(f"Поиск:    {avg(src_res, 0):.2e} с | {avg(src_res, 1):.1f} операций")
    print(f"Удаление: {avg(del_res, 0):.2e} с | {avg(del_res, 1):.1f} операций")
    print("Данные сохранены в aa_tree_metrics.csv")

if __name__ == "__main__":
    run_benchmark()