from sklearn.linear_model import LinearRegression

from sklearn import linear_model

if __name__ == '__main__':
    reg: LinearRegression = linear_model.LinearRegression()
    reg.fit([[13, 5, 7, 2], [11, 8, 7, 4], [5, 15, 19, 3], [2, 3, 5, 7], [1, 5, 9, 11]], [47, 49, 156, 25, 46])
    reg.coef_
    reg.intercept_
