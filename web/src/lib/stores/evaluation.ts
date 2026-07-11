import { writable } from 'svelte/store';
import type { EvaluationData } from '../types';

const initialEvaluationData: EvaluationData = {
    score: "0",
    evaluation: {
        requirement_match: {
            must_have_requirements: {},
            good_to_have_requirements: {},
            additional_screening_criteria: ""
        },
        qualitative_assessment: {},
        final_recommendation: "",
        summary_of_key_factors: []
    }
};

function createEvaluationStore() {
    const {subscribe, set} = writable<EvaluationData>(initialEvaluationData);

    return {
        subscribe,

        setEvaluationData(data: EvaluationData) {
            set(data);
        },

        resetEvaluationData() {
            set(initialEvaluationData);
        }
    };
}

export const evaluationStore = createEvaluationStore();