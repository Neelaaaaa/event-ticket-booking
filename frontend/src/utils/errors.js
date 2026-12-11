
export function getErrorMessage(error) {
  const detail = error?.response?.data?.detail;

  if (typeof detail === "string") {
    return detail;
  }

  if (Array.isArray(detail) && detail.length > 0) {
    return detail[0].msg || "Something went wrong. Please try again.";
  }

  if (error?.request && !error?.response) {
    return "Cannot reach the server. Is the backend running?";
  }

  return "Something went wrong. Please try again.";
}
