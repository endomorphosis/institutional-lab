#include "institutional.h"
int main(int argc, char** argv) {
    Env env = {0};
    float obs[2][OBS_SIZE] = {{0}}, acts[2][NUM_ATNS] = {{0}};
    float rewards[2] = {0}, terminals[2] = {0};
    puf_init(&env, NULL);
    for (int i = 0; i < 2; i++) {
        env.agents[i].observations = obs[i]; env.agents[i].actions = acts[i];
        env.agents[i].rewards = &rewards[i]; env.agents[i].terminals = &terminals[i];
    }
    puf_reset(&env);
    if (argc == 2 && strcmp(argv[1], "--trace") == 0) {
        float a, b;
        while (scanf("%f %f", &a, &b) == 2) {
            acts[0][0] = a; acts[1][0] = b; puf_step(&env);
            printf("%d %d %d %d %d %d %d %d %d %d %d\n", env.tick,
                env.ore[0], env.ore[1], env.material[0], env.material[1],
                env.biomass[0], env.biomass[1], env.growth, env.last_energy,
                env.rejected, (int)terminals[0]);
        }
        return 0;
    }
    if (argc == 3) {
        acts[0][0] = strtof(argv[1], NULL); acts[1][0] = strtof(argv[2], NULL);
        puf_step(&env);
        printf("{\"tick\":%d,\"ore\":[%d,%d],\"material\":[%d,%d],\"biomass\":[%d,%d],\"growth\":%d,\"energy\":%d,\"rejected\":%d}\n", env.tick, env.ore[0], env.ore[1], env.material[0], env.material[1], env.biomass[0], env.biomass[1], env.growth, env.last_energy, env.rejected);
        return 0;
    }
    acts[0][0] = 10; acts[1][0] = 10; puf_step(&env);
    assert(env.material[0] == 10 && env.material[1] == 10 && env.last_energy == 40);
    acts[0][0] = 12; acts[1][0] = 12; puf_step(&env);
    assert(env.rejected == 1 && env.tick == 1 && rewards[0] == 0);
    acts[0][0] = NAN; puf_step(&env); assert(env.rejected == 1);
    acts[0][0] = 1; acts[1][0] = 1;
    for (int i = 0; i < 7; i++) puf_step(&env);
    assert(env.tick == 0 && terminals[0] == 1 && env.boundary_reached == 1);
    puf_step(&env); assert(terminals[0] == 0 && env.tick == 1);
    puf_reset(&env);
    env.ore[0] = 3; env.material[0] = 97;
    acts[0][0] = 4; acts[1][0] = 0; puf_step(&env);
    assert(env.rejected == 1 && env.ore[0] == 3 && env.tick == 0);
    acts[0][0] = 3; puf_step(&env);
    assert(env.ore[0] == 0 && env.material[0] == 100);
    acts[0][0] = 1; puf_step(&env);
    assert(env.rejected == 1 && env.tick == 1 && env.ore[0] == 0);
    Dict logs = {0}; puf_log(&env.log, &logs); assert(logs.size == 3);
    for (int i = 0; i < logs.size; i++) { free(logs.items[i].str); free(logs.items[i].values); }
    free(logs.items);
    puts("native API smoke passed");
    return 0;
}
