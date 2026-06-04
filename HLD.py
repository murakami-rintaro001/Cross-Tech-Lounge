from collections import deque

# 重み無し木に対するHL分解を行う

class HLD:
    def __init__(self, n : int, G : list[list[int]], root=0):
        """
        n : 木の頂点数
        G : 隣接グラフ
        """
        self.N = n # 頂点数
        self.edge = G # 辺
        self.root = root # 根

        self.parent = [-1] * self.N # 親
        self.depth = [-1] * self.N # 深さ
        self.size = [0] * self.N # 頂点iを根とする部分木の超点数
        self.heavy_child = [-1] * self.N # 部分木の頂点数が一番大きい子供
        self.vertex = [-1] * self.N # 行きがけ順でi番目に訪れる頂点
        self.id = [-1] * self.N # 頂点vが行きがけ順で何番目に訪れるか
        self.head = [-1] * self.N # 頂点vを通るheavy pathの先頭(最も根側にある頂点)

        # 初期化
        self._dfs_size()
        self._dfs_hld()

    def _dfs_size(self):
        """各頂点を根とする部分木のサイズを求める(非再帰, dfs)"""
        stack = deque([[self.root, False], [self.root, True]])
        self.depth[self.root] = 0
        while stack:
            node, flag = stack.pop()
            if flag:
                # 行きがけ
                for child in self.edge[node]:
                    if self.parent[node] == child:
                        continue
                    stack.append([child, False])
                    stack.append([child, True])
                    self.parent[child] = node
                    self.depth[child] = self.depth[node] + 1
            else:
                # 帰りがけ
                max_size = 0
                for child in self.edge[node]:
                    if self.parent[node] == child:
                        continue
                    child_size = self.size[child]
                    self.size[node] += child_size
                    if child_size > max_size:
                        max_size = child_size
                        self.heavy_child[node] = child
                self.size[node] += 1
        return
    
    def _dfs_hld(self):
        """heavy child優先でdfsを行い、諸々の配列を構築する(非再帰 dfs)"""
        stack = deque([self.root])
        visited_count = 0 # 行きがけ順で到達済みの頂点数
        self.head[self.root] = self.root

        while stack:
            node = stack.pop()
            # vertex, idの更新
            self.vertex[visited_count] = node
            self.id[node] = visited_count
            visited_count += 1

            tmp_heavy_child = self.heavy_child[node]
            not_to_go = [self.parent[node], tmp_heavy_child]

            for child in self.edge[node]:
                # 親とheavy childはスキップ
                if child in not_to_go:
                    continue
                stack.append(child)
                self.head[child] = child
            
            # heav childは最後にstackに入れて子供の中で最初に遷移させる
            if tmp_heavy_child != -1:
                stack.append(tmp_heavy_child)
                self.head[tmp_heavy_child] = self.head[node]
        return
    
    def get_id(self, v : int) -> int:
        """頂点vのvertex配列上のindexを返す"""
        return self.id[v]
    
    def is_same_heavy_path(self, u : int, v : int) -> bool:
        """2つの頂点が同じheavy pathに属するか判定する"""
        return self.head[u] == self.head[v]
    
    def heavy_path_index(self, v : int) -> int:
        """頂点vがheavy pathの何番目の頂点かを返す"""
        return self.id[v] - self.id[self.head[v]]
    
    def heavy_path_group(self, v : int) -> list[int]:
        """頂点vが属するheavy pathの頂点を列挙する"""
        head = self.head[v]
        i = self.id[head]
        ret = []
        while i < self.N and self.head[self.vertex[i]] == head:
            ret.append(self.vertex[i])
            i += 1
        return ret
    
    def path_query(self, u : int, v : int) -> list[list[int]]:
        """
        2つの頂点を結ぶパス上のheavy path上のO(logN)個の区間集合を返す
        区間の情報はvertex上のindexで返す
        """
        ret = []
        while not self.is_same_heavy_path(u, v):
            head_u = self.head[u]
            head_v = self.head[v]
            # 属するheavy pathの頂点が深い方から登っていく
            if self.depth[head_u] > self.depth[head_v]:
                ret.append([self.id[head_u], self.id[u]])
                u = self.parent[head_u]
            else:
                ret.append([self.id[head_v], self.id[v]])
                v = self.parent[head_v]

        # 同じheavy pathに属している
        if self.depth[u] <= self.depth[v]:
            ret.append([self.id[u], self.id[v]])
        else:
            ret.append([self.id[v], self.id[u]])
        
        return ret
    
    def level_ancestor(self, v : int, depth : int) -> int:
        """
        レベル祖先クエリを解く
        頂点vの祖先で深さがdepthの頂点を返す
        O(logN)
        """
        # 深さが頂点より大きい場合エラー
        if self.depth[v] < depth:
            return -1
        
        # heavy path内に深さdの頂点が属するまで登る
        while self.depth[self.head[v]] > depth:
            v = self.parent[self.head[v]]
        
        dis = depth - self.depth[self.head[v]]
        return self.vertex[self.id[self.head[v]] + dis]
    
    def lca(self, u : int, v : int) -> int:
        """
        LCA(最小共通祖先)クエリを解く
        頂点u, vのLCA(最小共通祖先)を返す
        O(logN)
        """
        while not self.is_same_heavy_path(u, v):
            if self.id[u] < self.id[v]:
                v = self.head[v]
            else:
                u = self.head[v]
        if self.depth[u] < self.depth[v]:
            return u
        else:
            return v
    
    def distance_two_node(self, u: int, v : int) -> int:
        """
        2つの頂点u, vの距離を返す
        O(logN)
        """
        w = self.lca(u, v)
        return self.depth[u] + self.depth[v] - self.depth[w] * 2




if __name__ == "__main__":
    N = 19
    edge = [ [] for _ in range(N)]
    edge[0] = [9, 15]
    edge[1] = [10]
    edge[2] = [9]
    edge[3] = [6]
    edge[4] = [7, 15]
    edge[5] = [15]
    edge[6] = [3, 9, 12]
    edge[7] = [4]
    edge[8] = [12]
    edge[9] = [0, 2, 6, 18]
    edge[10] = [1, 14, 18]
    edge[11] = [12]
    edge[12] = [6, 8, 11, 16]
    edge[13] = [17]
    edge[14] = [10]
    edge[15] = [0, 4, 5]
    edge[16] = [12]
    edge[17] = [13, 18]
    edge[18] = [9, 10, 17]
    test = HLD(N, edge)
    for i in range(N):
        print("{}: {}, {}".format(i, test.size[i], test.heavy_child[i]))
    print("vertex")
    print(test.vertex)
    print("id")
    print(test.id)
    print("head")
    print(test.head)