"""Núcleo do autômato celular (Schiff, 2008, Seção 5.5.3).

Grade L x L de sítios ativos, cercada por um anel de sorvedouros (valor sempre 0,
contorno aberto). Vizinhança de von Neumann. Sítio com z >= 4 perde 4 grãos e cada
vizinho ganha 1. A atualização é síncrona: a cada passo, todos os sítios instáveis
tombam uma vez, simultaneamente.

A grade é um vetor 1D de tamanho (L+2)**2. Só a lista de sítios instáveis é
percorrida, de modo que o custo é proporcional ao número de tombamentos.
"""
import numpy as np
from numba import njit

THRESHOLD = 4


def interior_mask(L):
    """Máscara booleana (L+2)^2 que marca os sítios ativos."""
    mask = np.zeros((L + 2, L + 2), dtype=np.bool_)
    mask[1:-1, 1:-1] = True
    return mask.ravel()


class Sandpile:
    """Pilha de areia L x L com contorno aberto."""

    def __init__(self, L, seed=0):
        if L < 1:
            raise ValueError("L deve ser >= 1")
        self.L = L
        self.width = L + 2
        self.z = np.zeros(self.width**2, dtype=np.int32)
        self.inside = interior_mask(L)
        self.sites = np.flatnonzero(self.inside)
        self.rng = np.random.default_rng(seed)
        # Áreas de trabalho reaproveitadas entre avalanches.
        self._cur = np.empty(L * L, dtype=np.int64)
        self._nxt = np.empty(L * L, dtype=np.int64)
        self._queued = np.zeros(self.width**2, dtype=np.int64)
        self._visited = np.zeros(self.width**2, dtype=np.int64)
        self._clock = np.zeros(2, dtype=np.int64)  # [passo global, avalanche]

    @property
    def grid(self):
        """Cópia L x L dos sítios ativos."""
        return self.z.reshape(self.width, self.width)[1:-1, 1:-1].copy()

    def drive(self, sites):
        """Adiciona um grão em cada sítio (índices 1D), relaxando após cada um.

        Retorna três vetores: tamanho (tombamentos), área (sítios distintos) e
        duração (passos síncronos) da avalanche causada por cada grão.
        """
        sites = np.asarray(sites, dtype=np.int64)
        return _drive(self.z, self.width, self.inside, sites, self._cur,
                      self._nxt, self._queued, self._visited, self._clock)

    def add_random(self, n):
        """Adiciona n grãos em sítios ativos sorteados uniformemente."""
        return self.drive(self.sites[self.rng.integers(0, self.sites.size, n)])

    def add_at(self, row, col):
        """Adiciona um grão em (row, col), indexados a partir de 0."""
        s, a, t = self.drive([(row + 1) * self.width + col + 1])
        return int(s[0]), int(a[0]), int(t[0])


@njit(cache=True)
def _drive(z, w, inside, sites, cur, nxt, queued, visited, clock):
    n = sites.size
    size = np.zeros(n, dtype=np.int64)
    area = np.zeros(n, dtype=np.int64)
    duration = np.zeros(n, dtype=np.int64)
    offsets = (-w, w, -1, 1)  # von Neumann
    for g in range(n):
        x = sites[g]
        z[x] += 1
        if z[x] < 4:
            continue
        clock[1] += 1
        aval = clock[1]
        cur[0] = x
        ncur = 1
        s = 0
        a = 0
        t = 0
        while ncur > 0:
            t += 1
            s += ncur
            clock[0] += 1
            step = clock[0]
            # 1) todos os instáveis perdem 4 grãos
            for i in range(ncur):
                c = cur[i]
                z[c] -= 4
                if visited[c] != aval:
                    visited[c] = aval
                    a += 1
            # 2) os grãos chegam aos vizinhos (perdidos se saírem da grade)
            nn = 0
            for i in range(ncur):
                c = cur[i]
                for off in offsets:
                    v = c + off
                    if inside[v]:
                        z[v] += 1
                        if z[v] >= 4 and queued[v] != step:
                            queued[v] = step
                            nxt[nn] = v
                            nn += 1
                # sítio que continua instável sem receber novos grãos
                if z[c] >= 4 and queued[c] != step:
                    queued[c] = step
                    nxt[nn] = c
                    nn += 1
            for i in range(nn):
                cur[i] = nxt[i]
            ncur = nn
        size[g] = s
        area[g] = a
        duration[g] = t
    return size, area, duration
