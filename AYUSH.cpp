#include<iostream>
#include<vector>
#include<queue>
using namespace std;

void dijkstra(int graph[10][10], int n, int source)
{
    vector<int> dist(n, INF);
    vector<bool> visited(n, false);
    dist[source] = 0;
    for (int count = 0; count < n - 1; count++)
    {
        int u = -1;
        int minDisk = INF;
        for (int i = 0; i < n; i++)
        {
            if (!visited[i] && dist[i] < minDisk)
            {
                minDisk = dist[i];
                u = i;
            }
        }
        visited[u] = true;
    }
}