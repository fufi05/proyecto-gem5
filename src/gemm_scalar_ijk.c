/**
 * gemm_scalar.c
 * Multiplicacion de matrices densas C = A x B (precision simple, escalar).
 * Instrumentado con m5ops para aislar estrictamente la Region de Interes (ROI).
 */

#include <stdio.h>
#include <stdlib.h>
#include <math.h>

#ifdef GEM5
#include <gem5/m5ops.h>
static inline void roi_begin(void) { m5_reset_stats(0, 0); }
static inline void roi_end(void)   { m5_dump_stats(0, 0); }
#else
static inline void roi_begin(void) { }
static inline void roi_end(void)   { }
#endif

/**
 * Inicializa las matrices A y B con valores deterministas no triviales
 *        y limpia la matriz C. Ejecutado FUERA de la ROI.
 */
static void init_matrices(float *A, float *B, float *C, int n) {
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < n; j++) {
            A[i * n + j] = (float)((i + j) % 17) * 0.25f + 0.5f;
            B[i * n + j] = (float)((i * 3 + j) % 13) * 0.125f + 0.25f;
            C[i * n + j] = 0.0f;
        }
    }
}

/**
 * Nucleo GEMM escalar C = A x B. Ejecutado DENTRO de la ROI.
 */
static void gemm_scalar(const float * restrict A,
                        const float * restrict B,
                        float * restrict C,
                        int n) {
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < n; j++) {
            float sum = 0.0f;
            for (int k = 0; k < n; k++) {
                sum += A[i * n + k] * B[k * n + j];
            }
            C[i * n + j] = sum;
        }
    }
}

/**
 * Verifica el resultado contra una referencia independiente.
 *        Ejecutado FUERA de la ROI para no contaminar stats.txt.
 * Devuelve 0 si la matriz C es correcta, 1 si hay error numerico.
 */
static int check_results(const float *A, const float *B, const float *C, int n) {
    const float tol = 1e-3f;
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < n; j++) {
            float expected = 0.0f;
            for (int k = 0; k < n; k++) {
                expected += A[i * n + k] * B[k * n + j];
            }
            if (fabsf(C[i * n + j] - expected) > tol) {
                fprintf(stderr, "ERROR en C[%d,%d]: obtenido=%f, esperado=%f\n",
                        i, j, C[i * n + j], expected);
                return 1;
            }
        }
    }
    return 0;
}

int main(int argc, char *argv[]) {
    int n = 64;
    int do_verify = 0;

    if (argc >= 2) {
        n = atoi(argv[1]);
        if (n <= 0) {
            fprintf(stderr, "Uso: %s <N> [verify: 0|1]\n", argv[0]);
            return EXIT_FAILURE;
        }
    }
    if (argc >= 3) {
        do_verify = atoi(argv[2]);
    }

    size_t bytes = (size_t)n * (size_t)n * sizeof(float);
    float *A = (float *)malloc(bytes);
    float *B = (float *)malloc(bytes);
    float *C = (float *)malloc(bytes);

    if (!A || !B || !C) {
        fprintf(stderr, "Error: Fallo al reservar memoria para N=%d\n", n);
        free(A);
        free(B);
        free(C);
        return EXIT_FAILURE;
    }

    /* 1. Inicializacion (Fuera de la ROI) */
    init_matrices(A, B, C, n);

    /* 2. Region de Interes (ROI) */
    roi_begin();
    gemm_scalar(A, B, C, n);
    roi_end();

    /* 3. Verificacion opcional (Fuera de la ROI) */
    int status = EXIT_SUCCESS;
    if (do_verify || n <= 16) {
        if (check_results(A, B, C, n) == 0) {
            printf("VALIDACION EXITOSA (N=%d): C[0]=%.4f, C[N*N-1]=%.4f\n",
                   n, C[0], C[n * n - 1]);
        } else {
            status = EXIT_FAILURE;
        }
    } else {
        /* Impresion minima para evitar que el compilador elimine C por dead-code */
        printf("GEMM COMPLETADO (N=%d): C[0]=%.4f, C[N*N-1]=%.4f\n",
               n, C[0], C[n * n - 1]);
    }

    free(A);
    free(B);
    free(C);
    return status;
}