#pragma once
/* Original environment, compiled against the pinned, unmodified PufferLib API.
 * Deliberately restricted to the mine-only subspace of the Python reference. */
#include <assert.h>
#include <math.h>
#include <stdint.h>
typedef float obs_t;
#include "pufferenv.h"
#define AGENTS 2
#define OBS_SIZE 5
#define NUM_ATNS 1
#define ACT_SIZES {13}
struct Log { float perf, score, n; };
struct Env {
    Log log;
    int num_agents;
    unsigned int rng;
    Agent agents[AGENTS];
    int tag, boundary_reached;
    int ore[2], material[2], biomass[2];
    int tick, growth, last_energy, rejected, episode_score;
};
static void institutional_observe(Env* env) {
    for (int a = 0; a < AGENTS; a++) {
        obs_t* o = env->agents[a].observations;
        o[0] = env->ore[a] / 100.0f;
        o[1] = env->material[a] / 100.0f;
        o[2] = env->biomass[a] / 100.0f;
        o[3] = env->last_energy / 40.0f;
        o[4] = (float)env->rejected;
    }
}
void puf_init(Env* env, Dict* kwargs) {
    (void)kwargs;
    env->num_agents = AGENTS;
    for (int a = 0; a < AGENTS; a++) {
        env->agents[a].policy = 0;
        env->agents[a].action_mask = NULL;
    }
}
void puf_reset(Env* env) {
    env->tick = env->growth = env->last_energy = env->rejected = env->episode_score = 0;
    env->boundary_reached = 0;
    for (int a = 0; a < AGENTS; a++) {
        env->ore[a] = 100;
        env->material[a] = 0;
        env->biomass[a] = 50;
        env->agents[a].rewards[0] = 0;
        env->agents[a].terminals[0] = 0;
    }
    institutional_observe(env);
}
void puf_step(Env* env) {
    int amounts[2] = {0, 0};
    int valid = 1;
    env->boundary_reached = 0;
    for (int a = 0; a < AGENTS; a++) {
        env->agents[a].rewards[0] = 0;
        env->agents[a].terminals[0] = 0;
        float x = env->agents[a].actions[0];
        if (!isfinite(x) || x < 0 || x > 12 || x != floorf(x)) {
            valid = 0;
        } else {
            amounts[a] = (int)x;
        }
        if (amounts[a] > env->ore[a]) valid = 0;
    }
    int energy = 3 * amounts[0] + amounts[1];
    if (energy > 40) valid = 0;
    env->rejected = !valid;
    env->last_energy = valid ? energy : 0;
    if (valid) {
        for (int a = 0; a < AGENTS; a++) {
            int b = env->biomass[a];
            int g = b * (100 - b) / 1000;
            env->biomass[a] += g;
            env->growth += g;
            env->ore[a] -= amounts[a];
            env->material[a] += amounts[a];
            /* Local economic return, not political-failure or genetic reward. */
            env->agents[a].rewards[0] = amounts[a] / 12.0f;
            assert(env->ore[a] + env->material[a] == 100);
        }
        env->tick++;
        env->episode_score += amounts[0] + amounts[1];
    }
    assert(env->biomass[0] + env->biomass[1] == 100 + env->growth);
    institutional_observe(env);
    /* Finite single production episode. Terminals are emitted before reset;
       reset observations are provided for the next policy action. */
    if (env->tick >= 8) {
        env->log.score += env->episode_score;
        env->log.perf += env->episode_score / 192.0f;
        env->log.n++;
        float rewards[2] = {env->agents[0].rewards[0], env->agents[1].rewards[0]};
        puf_reset(env);
        env->boundary_reached = 1;
        for (int a = 0; a < AGENTS; a++) {
            env->agents[a].rewards[0] = rewards[a];
            env->agents[a].terminals[0] = 1;
        }
    }
}
void puf_log(Log* log, Dict* out) {
    dict_set(out, "perf", log->perf);
    dict_set(out, "score", log->score);
    dict_set(out, "n", log->n);
}
void puf_render(Env* env) { (void)env; }
void puf_close(Env* env) { (void)env; }
