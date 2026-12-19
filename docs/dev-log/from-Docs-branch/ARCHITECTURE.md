# AeroSync AI Architecture

## Current MVP Architecture

```
User
 |
 v
AI Query Interface
 |
 v
Gemini API
 |
 v
SQLite Database
 |
 v
Strava Data
```

---

# Future Architecture

```
Users

 |

Frontend

 |

FastAPI Backend

 |

PostgreSQL Database

 |

Analytics Engine

 |

AI Agent

 |

External Fitness APIs
```

---

# Design Principles

## Accuracy First

AI should explain verified calculations.

---

## Modular Design

Each component should be replaceable.

Example:

SQLite → PostgreSQL

Gemini → Local AI

Strava → Multiple APIs
