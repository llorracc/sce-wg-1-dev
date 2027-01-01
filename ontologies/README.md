# Ontologies

The ontologies of the working group. Each lives in a folder of its own, with its README, its version, its changelog and
its license, and is released on its own.

| folder | what it defines |
|---|---|
| [`probability-distributions/`](probability-distributions/) | the probability distributions the schemas and toolkits write: families, charts and the conversions between them, the operators that build laws from laws, and the rule deciding when two written laws are the same law |
| [`buffer-stock-models/`](buffer-stock-models/) | buffer-stock saving models: the model classes and the borrowing-constraint scenarios, their axioms, the conditions and BST's results, its three targets as numbers that a solution gives, what each written form denotes, and when two statements of a model are the same model; its laws are written on the ontology of probability distributions |
| [`numerical-techniques/`](numerical-techniques/) | the numerical techniques by which a toolkit approximates the tasks of a solution and a simulation: the kinds of task, each with what it takes and gives and defined by its exact object, the techniques with their arguments and limits, the roles at a task, such as the distribution integrated against or the starting point, and the objects built once and handed to toolkits; its approximations of distributions are the ontology of probability distributions' |
