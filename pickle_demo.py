import pickle

# Pack
integers = [1, 2, 3, 4, 5]

with open("pickle-example.p", "wb") as pfile:
    pickle.dump(integers, pfile)

# Unpack
with open("pickle-example.p", "rb") as pfile:
    integers = pickle.load(pfile)

print(integers)
