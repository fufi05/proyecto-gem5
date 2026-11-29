#include <pthread.h>
#include "bench.h"

typedef struct {
  int tid, nthreads, n;
  float *A, *B, *C;
} Task;

static void *worker(void *arg) {
  Task *t = (Task *)arg;
  int n = t->n;
  int start = (t->tid * n) / t->nthreads;
  int end   = ((t->tid + 1) * n) / t->nthreads;

  for (int i = start; i < end; i++) {
    for (int k = 0; k < n; k++) {
      float a = t->A[i * n + k];
      for (int j = 0; j < n; j++) {
        t->C[i * n + j] += a * t->B[k * n + j];
      }
    }
  }
  return NULL;
}

int main(int argc, char **argv) {
  int n = atoi(argv[1]);
  int nthreads = (argc > 2) ? atoi(argv[2]) : 1;

  float *A = mat(n), *B = mat(n), *C = mat(n);
  init(A, n, 3);
  init(B, n, 5);
  for (int i = 0; i < n * n; i++) C[i] = 0.0f;

  pthread_t threads[nthreads];
  Task tasks[nthreads];

  ROI_BEGIN();
  for (int t = 0; t < nthreads; t++) {
    tasks[t] = (Task){t, nthreads, n, A, B, C};
    if (t > 0) pthread_create(&threads[t], NULL, worker, &tasks[t]);
  }
  worker(&tasks[0]);
  for (int t = 1; t < nthreads; t++) {
    pthread_join(threads[t], NULL);
  }
  ROI_END();

  printf("checksum=%.6e\n", checksum(C, n));
  return 0;
}
