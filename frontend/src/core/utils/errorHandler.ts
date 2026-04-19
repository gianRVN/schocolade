export function getErrorMessage(e: unknown): string {
  if (e instanceof TypeError) return 'Unable to reach the server. Make sure the backend is running.';
  if (e instanceof Error) return e.message;
  return 'Something went wrong';
}
