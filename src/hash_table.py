"""개별 체이닝 해시 테이블: 주제 08의 것을 문자열 키 전용으로 다시 만든 것.

칸마다 연결 리스트를 둔다. 같은 칸에 떨어진 키는 그 리스트에 이어 붙인다.
Python의 dict, set, 내장 hash()를 쓰지 않는다. hash()를 쓰지 않는 이유는
실행할 때마다 문자열 해시값이 바뀌어 실험을 다시 돌리면 다른 숫자가 나오기 때문이다.
"""

R = 31  # 호너 방식의 가중치. 주제 08과 같다.


def horner_hash(key, m):
    """h <- (R * h + code(c)) mod M. 글자마다 나머지를 취해 h가 M보다 커지지 않는다."""
    h = 0
    for c in key:
        h = (R * h + ord(c)) % m
    return h


def horner_steps(key, m):
    """호너 해시를 한 글자씩 계산한 과정 [(이전 h, 글자, 다음 h), ...]. 화면에 근거를 보일 때 쓴다."""
    steps = []
    h = 0
    for c in key:
        nh = (R * h + ord(c)) % m
        steps.append((h, c, nh))
        h = nh
    return steps


class _Node:
    __slots__ = ("key", "value", "next")

    def __init__(self, key, value, next_node):
        self.key = key
        self.value = value
        self.next = next_node


class HashTable:
    def __init__(self, capacity=16, max_load=1.0):
        if capacity < 1:
            raise ValueError("capacity는 1 이상이어야 합니다")
        self._m = capacity
        self._n = 0
        self._max_load = max_load        # None이면 칸 수를 바꾸지 않는다
        self._heads = [None] * capacity  # 칸마다 연결 리스트의 첫 노드

    def __len__(self):
        return self._n

    def __contains__(self, key):
        return self._node(key)[0] is not None

    @property
    def capacity(self):
        return self._m

    @property
    def load_factor(self):
        return self._n / self._m

    def chains(self):
        """칸마다 [(키, 값), ...]를 리스트의 맨 앞 노드부터 돌려준다. 화면에 그릴 때 쓴다."""
        out = []
        for node in self._heads:
            items = []
            while node is not None:
                items.append((node.key, node.value))
                node = node.next
            out.append(items)
        return out

    def _node(self, key):
        """(key가 있는 노드 또는 None, 비교한 노드 수)"""
        node = self._heads[horner_hash(key, self._m)]
        compared = 0
        while node is not None:
            compared += 1
            if node.key == key:
                return node, compared
            node = node.next
        return None, compared

    def find(self, key):
        """(값 또는 None, 비교한 노드 수). 빈 칸이면 0이다."""
        node, compared = self._node(key)
        return (node.value if node else None), compared

    def get(self, key):
        return self.find(key)[0]

    def put(self, key, value):
        node, _ = self._node(key)
        if node is not None:
            node.value = value
            return
        i = horner_hash(key, self._m)
        self._heads[i] = _Node(key, value, self._heads[i])  # 맨 앞에 넣는다
        self._n += 1
        if self._max_load is not None and self.load_factor > self._max_load:
            self._resize(2 * self._m)

    def _resize(self, new_m):
        old = self._heads
        self._m = new_m
        self._n = 0
        self._heads = [None] * new_m
        for node in old:
            while node is not None:
                self.put(node.key, node.value)
                node = node.next


class LinearProbingHashTable:
    """같은 인터페이스를 가진 선형 탐지 해시 테이블.

    충돌하면 ``(처음 칸 + 1) % M``을 반복해 빈 칸을 찾는다. 삭제 기능이
    없으므로 tombstone은 필요하지 않다.
    """

    def __init__(self, capacity=16, max_load=0.7):
        if capacity < 1:
            raise ValueError("capacity는 1 이상이어야 합니다")
        self._m = capacity
        self._n = 0
        self._max_load = max_load
        self._keys = [None] * capacity
        self._values = [None] * capacity

    def __len__(self):
        return self._n

    def __contains__(self, key):
        return self.find(key)[0] is not None

    @property
    def capacity(self):
        return self._m

    @property
    def load_factor(self):
        return self._n / self._m

    def probe_indices(self, key):
        """검색하며 실제로 들여다보는 칸 번호를 순서대로 돌려준다."""
        start = horner_hash(key, self._m)
        indices = []
        for offset in range(self._m):
            i = (start + offset) % self._m
            indices.append(i)
            if self._keys[i] is None or self._keys[i] == key:
                break
        return indices

    def find(self, key):
        """(값 또는 None, 들여다본 칸 수). 실패 시 빈 칸도 한 번 센다."""
        indices = self.probe_indices(key)
        for looked, i in enumerate(indices, start=1):
            if self._keys[i] is None:
                return None, looked
            if self._keys[i] == key:
                return self._values[i], looked
        return None, self._m

    def get(self, key):
        return self.find(key)[0]

    def put(self, key, value):
        current, _ = self.find(key)
        if current is not None:
            for i in self.probe_indices(key):
                if self._keys[i] == key:
                    self._values[i] = value
                    return

        if self._max_load is not None and (self._n + 1) / self._m > self._max_load:
            self._resize(2 * self._m)

        for i in self.probe_indices(key):
            if self._keys[i] is None:
                self._keys[i] = key
                self._values[i] = value
                self._n += 1
                return
        raise OverflowError("선형 탐지 테이블이 가득 찼습니다")

    def slots(self):
        """화면 표시용 [(키, 값) 또는 None, ...] 스냅샷."""
        return [None if key is None else (key, self._values[i])
                for i, key in enumerate(self._keys)]

    def _resize(self, new_m):
        old_keys = self._keys
        old_values = self._values
        self._m = new_m
        self._n = 0
        self._keys = [None] * new_m
        self._values = [None] * new_m
        for i, key in enumerate(old_keys):
            if key is not None:
                self.put(key, old_values[i])

