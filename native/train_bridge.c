/* Thin owned wrapper around the unchanged pinned native environment callbacks. */
#include "institutional.h"
typedef struct {
    Env env;
    float obs[2][OBS_SIZE], acts[2][NUM_ATNS], rewards[2], terminals[2];
} TrainingBridge;
void* lab_create(void) {
    TrainingBridge* b = calloc(1, sizeof(TrainingBridge));
    if (!b) return NULL;
    puf_init(&b->env, NULL);
    for (int i=0; i<2; i++) {
        b->env.agents[i].observations=b->obs[i]; b->env.agents[i].actions=b->acts[i];
        b->env.agents[i].rewards=&b->rewards[i]; b->env.agents[i].terminals=&b->terminals[i];
    }
    puf_reset(&b->env);
    return b;
}
void lab_reset(void* ptr) { puf_reset(&((TrainingBridge*)ptr)->env); }
void lab_destroy(void* ptr) { if(ptr) { puf_close(&((TrainingBridge*)ptr)->env); free(ptr); } }
double lab_step(void* ptr, int a, int c, int* state) {
    TrainingBridge* b=ptr;
    b->acts[0][0]=(float)a; b->acts[1][0]=(float)c;
    puf_step(&b->env);
    state[0]=b->env.tick; state[1]=b->env.ore[0]; state[2]=b->env.ore[1];
    state[3]=(int)b->terminals[0]; state[4]=b->env.rejected;
    return (double)b->rewards[0]+(double)b->rewards[1];
}
