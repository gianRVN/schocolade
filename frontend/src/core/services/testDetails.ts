import { post } from './api';
import type { GetTestDetailParam, ListTestDetailsParam } from 'src/core/types/testDetails.ts';

export const postTestDetailOptionsService = () => post('/test_detail/options');

export const postTestDetailListService = (params: ListTestDetailsParam) => post('/test_detail/list', params);

export const postTestDetailReadService = (params: GetTestDetailParam) => post('/test_detail/read', params);